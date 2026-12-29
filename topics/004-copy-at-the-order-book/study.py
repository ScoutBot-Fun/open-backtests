"""Order-book export -> entries.parquet with nothing that names a wallet, a market or a moment.

The export (leader signals plus the order books our engine stored) is private because it lists
the wallets our product follows. This script is published so the method can be read and checked;
readers start from data-pack/004/entries.parquet.

usage: python study.py --export DIR --markets markets.json --out DIR
"""
import argparse
import json
import pathlib

import duckdb
import numpy as np
import pandas as pd

STAKE = 10.0          # dollars per entry
STALE_MS = 60_000     # a book older than this counts as missing
BAD_BOOK = 0.05       # best ask this far under the leader's price looks like a stale book
BAD_DAY = 0.03        # drop a day when more than this share of its books look stale
RARE = 100            # blank the leader's price in kinds of market with fewer rows than this


def walk(prices, sizes, stake=STAKE):
    """Average price for spending `stake` from the lowest ask up; nan when the book is too thin."""
    prices, sizes = np.nan_to_num(prices), np.nan_to_num(sizes)
    left, shares = np.full(len(prices), stake), np.zeros(len(prices))
    for p, z in zip(prices.T, sizes.T):
        usd = np.minimum(left, p * z)
        left = left - usd
        shares += np.divide(usd, p, out=np.zeros(len(p)), where=p > 0)
    return np.where(left < 1e-6, stake / np.where(shares > 0, shares, 1), np.nan)


def markets(path):
    rows = []
    for m in json.load(open(path)):
        pay = [float(x) for x in json.loads(m["outcomePrices"] or "[]")]
        settled = m["closed"] and sorted(pay) in ([0, 1], [.5, .5])
        rate = float((m["feeSchedule"] or {}).get("rate") or 0) if m["feesEnabled"] else 0.0
        for i, token in enumerate(json.loads(m["clobTokenIds"] or "[]")):
            rows.append((token, m["event"] or m["slug"], pay[i] if settled else None, rate,
                         bool(m["sportsMarketType"] or m["gameStartTime"]),
                         "updown" in m["slug"] or "up-or-down" in m["slug"]))
    return pd.DataFrame(rows, columns=["token_id", "event", "payout", "fee_rate", "sport", "updown"]).drop_duplicates("token_id")


def first_signals(export, market_table):
    """First leader buy per market side, joined to the last book written at or before our decision."""
    con = duckdb.connect()
    con.register("k", market_table)
    types = "types={'token_id':'VARCHAR','leader':'VARCHAR','condition_id':'VARCHAR'}"
    con.execute(f"""create table s as select signal_id, token_id, leader_price::double lp, leader_notional_usd::double usd,
        block_time_ms::bigint bt, coalesce(decision_ms::bigint, received_ms::bigint + 2000, block_time_ms::bigint + 2600) dm, decision_ms is not null decided
      from read_csv('{export}/*_signals*.csv.gz', {types}, union_by_name=true) where side = 'BUY'""")
    con.execute(f"""create table b as select * from read_csv('{export}/*_books-*.csv.gz', header=true, delim=',', nullstr='',
        types={{'token_id':'VARCHAR'}})""")
    return con.execute("""select s.*, b.* exclude (token_id), k.* exclude (token_id),
        strftime(to_timestamp(bt / 1000) + interval 8 hour, '%m-%d') as d
      from s asof left join b on s.token_id = b.token_id and s.dm >= b.write_ms
      left join k on k.token_id = s.token_id
      qualify row_number() over (partition by s.token_id order by bt, dm, signal_id) = 1""").df()


def entries(x):
    fresh = x.write_ms.notna() & (x.dm - x.write_ms <= STALE_MS)
    x["entry"] = np.where(fresh, walk(x[[f"ask{i}_price" for i in range(1, 6)]].to_numpy(float),
                                      x[[f"ask{i}_size" for i in range(1, 6)]].to_numpy(float)), np.nan)
    usable = fresh & x.lp.between(.05, .95)
    share = (x.ask1_price < x.lp - BAD_BOOK)[usable].groupby(x.d[usable]).mean()
    x["day_kept"] = ~(x.d.map(share) > BAD_DAY)
    x["over"] = np.select([x.entry <= x.lp + h + 1e-9 for h in (0, .01, .03)], ["0", "1", "3"], "more")
    x.loc[x.entry.isna(), "over"] = "none"
    return x


def exact(kept, draws=5000, seed=1):
    """The same numbers from unrounded prices, with event-level ranges for the groups events.parquet leaves out."""
    kept = kept[kept.payout.notna()]
    out = {}
    can, cannot = kept.over == "0", kept.over != "0"
    for name, mask, col in (("primary", can, "entry"), ("chase_1c", kept.over.isin(["0", "1"]), "entry"),
                            ("chase_3c", kept.over.isin(["0", "1", "3"]), "entry"), ("no_cap", kept.over != "none", "entry"),
                            ("leader_all", can | cannot, "lp"), ("leader_we_could_buy", can, "lp"),
                            ("leader_we_could_not", cannot, "lp"), ("within_3s", can & (kept.dm - kept.bt <= 3000), "entry"),
                            ("over_3s", can & (kept.dm - kept.bt > 3000), "entry"), ("sport", can & kept.sport.eq(True), "entry"),
                            ("not_sport", can & kept.sport.eq(False), "entry"), ("without_updown", can & kept.updown.eq(False), "entry")):
        d = kept[mask & kept[col].between(.05, .95)]
        r = d.payout / d[col] - 1 - d.fee_rate * (1 - d[col])
        g = r.groupby(d.event).agg(["sum", "count"]).to_numpy()
        rng = np.random.default_rng(seed)
        b = np.array([g[rng.integers(0, len(g), len(g))].sum(0) for _ in range(draws)])
        lo, hi = np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])
        out[name] = {"n": len(d), "events": len(g), "ret": round(float(r.mean()), 4), "lo": round(float(lo), 4), "hi": round(float(hi), 4)}
    return out


def publish(x):
    """Two tables that cannot be joined back to a wallet.

    entries: one row per signal, no event, no day, prices rounded to a cent.
    events:  one row per event among the signals we could enter, count, summed return before fees (rounded to 0.1)
             and summed fee (rounded to 0.01),
             which is all the bootstrap needs. Both tables are sorted by value, so row order says nothing.
    A single table with an event number would not do: whoever recognises the event from its set of
    prices could look up the few wallets that bought there at that price.
    """
    x = x[x.day_kept & x.payout.notna() & (x.lp.between(.05, .95) | x.entry.between(.05, .95))]
    rows = pd.DataFrame({
        "leader_price": x.lp.round(2), "entry": x.entry.round(2), "over": x.over, "payout": x.payout,
        "fee_rate": x.fee_rate, "sport": x.sport, "updown": x.updown, "within_3s": x.dm - x.bt <= 3000})
    kind = rows.groupby(["fee_rate", "sport", "updown", "payout"]).leader_price.transform("size")
    rows.loc[kind < RARE, "leader_price"] = np.nan
    can = x[(x.over == "0") & x.entry.between(.05, .95)]
    events = pd.DataFrame({"event": can.event, "n": 1, "gross_sum": can.payout / can.entry - 1,
                           "fee_sum": can.fee_rate * (1 - can.entry)}).groupby("event").sum().round({"gross_sum": 1, "fee_sum": 2})
    return (rows.sort_values(list(rows)).reset_index(drop=True),
            events.sort_values(["n", "gross_sum", "fee_sum"]).reset_index(drop=True))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    for name in ("export", "markets", "out"):
        a.add_argument(f"--{name}", required=True)
    a = a.parse_args()
    x = entries(first_signals(a.export, markets(a.markets)))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, table in zip(("entries", "events"), publish(x)):
        table.to_parquet(out / f"{name}.parquet", index=False, compression="zstd")
    kept = x[x.day_kept]
    can = kept[(kept.over == "0") & kept.entry.between(.05, .95)]
    meta = {"first_signals": len(x), "days": int(x.d.nunique()), "days_kept": int(kept.d.nunique()),
            "signals_on_kept_days": len(kept), "in_price_range": int(kept.lp.between(.05, .95).sum()),
            "could_enter": len(can), "could_enter_unsettled": int(can.payout.isna().sum()),
            "exact": exact(kept) | {"primary_all_days": exact(x)["primary"]},
            "delay_s_median": round(float((x.dm - x.bt)[x.decided].median()) / 1000, 1),
            "delay_s_p90": round(float((x.dm - x.bt)[x.decided].quantile(.9)) / 1000, 1)}
    (out / "counts.json").write_text(json.dumps(meta, indent=1))
    print(meta)
