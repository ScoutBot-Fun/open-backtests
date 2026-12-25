"""Topic 001: does waiting for several smart wallets beat following the first one?

    python topics/001-smart-money-consensus/study.py --data data/base --out data/001

Reads the slim files from pipeline/polymarket/fetch.py and config.json. Writes:
  wallets.parquet  every wallet that passed the activity filter, per month, with its rank
  entries.parquet  one row per simulated entry (list, month, market side, consensus level)
Rules are fixed in PREREG.md. Nothing here looks at a payout before the wallet lists are chosen.
"""
import argparse
import datetime as dt
import json
import pathlib
import sys

import duckdb

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "pipeline" / "polymarket"))
from classify import CATEGORY, FEE_RATE, GROUP, START_KNOWN  # noqa: E402


def epoch(day: str) -> int:
    return int(dt.datetime.fromisoformat(day).replace(tzinfo=dt.timezone.utc).timestamp())


def next_month(day: str) -> str:
    d = dt.date.fromisoformat(day)
    return str((d.replace(day=1) + dt.timedelta(32)).replace(day=1))


def prepare(con, data: pathlib.Path) -> None:
    """Markets with category and settlement time, and daily wallet totals."""
    con.execute(f"""
      create or replace table markets as
      with s as (select market, min(settled_ts) settled_ts from read_parquet('{data}/settled/*.parquet') group by 1),
      t as (select market, any_value(slug) slug, any_value(event_slug) event_slug, any_value(event_title) event_title,
                   any_value(question) question, epoch(min(created_at))::bigint created_ts, min(end_date) end_date,
                   max(payout) filter (where outcome = 0) pay0, max(payout) filter (where outcome = 1) pay1
            from read_parquet('{data}/tokens.parquet') group by 1)
      select t.*, s.settled_ts, {CATEGORY} category, {GROUP} grp from t left join s using (market)""")
    con.execute(f"alter table markets add column start_ts bigint")
    con.execute(f"update markets set start_ts = epoch(end_date)::bigint where {START_KNOWN}")
    con.execute("create or replace table daily (day_ts bigint, wallet ubigint, market ubigint, outcome tinyint,"
                " buy_sh double, buy_usd double, sell_sh double, sell_usd double)")
    for f in sorted((data / "fills").glob("*.parquet")):
        con.execute(f"""insert into daily
          select {epoch(f.stem)}, wallet, market, outcome,
                 sum(size) filter (where is_buy), sum(size * price) filter (where is_buy),
                 sum(size) filter (where not is_buy), sum(size * price) filter (where not is_buy)
          from read_parquet('{f}') group by all""")


def choose(con, cfg: dict, fold: str) -> None:
    """Rank wallets on markets created in the lookback and settled before the fold starts."""
    d = epoch(fold)
    con.execute(f"""
      insert into wallets
      with m as (select market, grp, pay0, pay1 from markets
                 where created_ts >= {d - cfg['lookback_days'] * 86400} and settled_ts < {d}
                   and pay0 is not null and pay1 is not null),
      x as (select wallet, market, grp, outcome, sum(coalesce(buy_sh, 0)) bs, sum(coalesce(buy_usd, 0)) bu,
                   sum(coalesce(sell_sh, 0)) ss, sum(coalesce(sell_usd, 0)) su,
                   any_value(case outcome when 0 then pay0 else pay1 end) pay
            from daily join m using (market) where day_ts < {d} group by all),
      pm as (select wallet, grp, market, sum(bs * pay - bu + su - ss * pay) pnl, sum(bu) bu, sum(bs + ss) gross,
                    abs(sum(case outcome when 0 then bs - ss else ss - bs end)) net
             from x group by all),
      pe as (select wallet, grp, sum(pnl) pnl, sum(bu) bu, sum(gross) gross, sum(net) net from pm group by all),
      w as (select wallet, count(*) events, sum(pnl) pnl, sum(bu) buy_usd, sum(net) / sum(gross) one_sided,
                   avg(pnl) / nullif(stddev_samp(pnl) / sqrt(count(*)), 0) t
            from pe group by 1),
      e as (select * from w where events >= {cfg['min_events']} and buy_usd >= {cfg['min_buy_usd']}
              and one_sided >= {cfg['min_one_sided']}),
      r as (select wallet, row_number() over (order by t desc, wallet) rk from e where t >= {cfg['min_t']} and pnl > 0)
      select '{fold}', e.*, case when rk <= {cfg['top_n']} then rk end from e left join r using (wallet)""")


def signals(con, cfg: dict, data: pathlib.Path, fold: str) -> None:
    """First time each eligible wallet's net spend on one side of a market reaches signal_usd."""
    end = min(epoch(next_month(fold)), epoch(cfg["data_to"]) + 86400)
    con.execute(f"create or replace temp table el as select wallet from wallets where fold = '{fold}'")
    con.execute("create or replace temp table f (ts bigint, wallet ubigint, market ubigint, outcome tinyint, usd double)")
    for p in sorted((data / "fills").glob("*.parquet")):
        if epoch(p.stem) < end:
            con.execute(f"""insert into f select ts, wallet, market, outcome,
                              sum(case when is_buy then size * price else -size * price end)
                            from read_parquet('{p}') semi join el using (wallet) group by all""")
    con.execute(f"""
      insert into signals
      with c as (select *, sum(usd) over (partition by wallet, market, outcome order by ts) cum from f),
      h as (select wallet, market, outcome, min(ts) ts from c where cum >= {cfg['signal_usd']} group by all)
      select '{fold}', wallet, market, outcome, ts from h
      qualify row_number() over (partition by wallet, market order by ts, outcome) = 1""")
    con.execute(f"delete from signals where fold = '{fold}' and ts < {epoch(fold) - cfg['window_hours'] * 3600}")


def link(con, cfg: dict, fold: str) -> None:
    """Exploratory (not preregistered): group smart wallets that keep signalling together.

    Two wallets are linked when they signalled the same side within link_s seconds at least
    link_min times and in at least link_share of the less active wallet's signals.
    """
    pairs = con.execute(f"""
      with s as (select s.* from signals s join wallets w using (fold, wallet) where fold = '{fold}' and rk is not null),
      n as (select wallet, count(*) n from s group by 1)
      select a.wallet, b.wallet from s a join s b on a.market = b.market and a.outcome = b.outcome
        and a.wallet < b.wallet and abs(a.ts - b.ts) <= {cfg['link_s']}
      join n na on na.wallet = a.wallet join n nb on nb.wallet = b.wallet
      group by a.wallet, b.wallet, na.n, nb.n
      having count(*) >= {cfg['link_min']} and count(*) >= {cfg['link_share']} * least(na.n, nb.n)""").fetchall()
    root = {}

    def find(x):
        while root.get(x, x) != x:
            x = root[x]
        return x

    for a, b in pairs:
        a, b = find(a), find(b)
        root[max(a, b)] = min(a, b)
    wallets = [w for (w,) in con.execute("select wallet from wallets where fold = ? and rk is not null", [fold]).fetchall()]
    if wallets:
        con.executemany("insert into owners values (?, ?, ?)", [(fold, w, find(w)) for w in wallets])


def entries(con, cfg: dict, fold: str) -> None:
    """For each wallet list, the first moment a market side reaches each consensus level."""
    size = con.execute("select count(*) from wallets where fold = ? and rk is not null", [fold]).fetchone()[0]
    lists = [("smart", f"select wallet from wallets where fold = '{fold}' and rk is not null")]
    for seed in range(1, cfg["placebo_seeds"] + 1):
        lists.append((f"random{seed:02d}", f"""select wallet from wallets where fold = '{fold}' and rk is null
                       order by md5(wallet::varchar || '-{seed}') limit {size}"""))
    link(con, cfg, fold)
    runs = [(cfg["window_hours"], name, sql, "wallet") for name, sql in lists]
    runs += [(1, *lists[0], "wallet"), (cfg["window_hours"], "smart_linked", lists[0][1], "owner")]
    for w_h, name, sql, who in runs:
        con.execute(f"""
              insert into entries
              with s as (select market, outcome, ts, wallet from signals left join owners using (fold, wallet)
                         where fold = '{fold}' and wallet in ({sql})
                         qualify row_number() over (partition by market, outcome, {who} order by ts, wallet) = 1),
              k as (select market, outcome, wallet, ts,
                      count(*) over (partition by market, outcome order by ts
                                     range between {w_h * 3600} preceding and current row) k
                    from s),
              l as (select unnest({cfg['levels']}) lv)
              select '{name}', {w_h}, '{fold}', market, outcome, lv, min(ts), first(wallet order by ts, wallet)
              from k join l on k >= lv where ts >= {epoch(fold)} group by market, outcome, lv""")


def price(con, cfg: dict, data: pathlib.Path) -> None:
    """Follower price: VWAP of other people's aggressive buys shortly after the signal."""
    a, b = cfg["entry_from_s"], cfg["entry_to_s"]
    con.execute("create or replace temp table need as select distinct market, outcome, ts, wallet from entries")
    con.execute(f"""create or replace temp table nb as
      select *, unnest(range((ts + {a}) // 125, (ts + {b}) // 125 + 1)) b from need""")
    con.execute("create or replace temp table px (market ubigint, outcome tinyint, ts bigint, wallet ubigint, sh double, usd double)")
    for p in sorted((data / "fills").glob("*.parquet")):
        if epoch(p.stem) >= epoch(cfg["folds"][0]):
            con.execute(f"""insert into px
              select n.market, n.outcome, n.ts, n.wallet, sum(f.size), sum(f.size * f.price)
              from read_parquet('{p}') f join nb n on f.market = n.market and f.outcome = n.outcome and f.ts // 125 = n.b
              where f.is_taker and f.is_buy and f.wallet <> n.wallet and f.ts between n.ts + {a} and n.ts + {b}
              group by all""")
    rates = " ".join(f"when '{k}' then {v}" for k, v in FEE_RATE.items())
    con.execute(f"""create or replace table result as
      with p as (select market, outcome, ts, wallet, sum(usd) / sum(sh) price from px group by all),
      o as (select e.list, e.win, e.fold, e.market, e.outcome, count(*) opp from entries e
              join entries q on q.list = e.list and q.win = e.win and q.fold = e.fold and q.market = e.market
                and q.outcome <> e.outcome and q.level = 1 and q.ts <= e.ts
            where e.level = 3 group by all)
      select e.list, e.win as window_h, e.fold, e.level, e.outcome, e.ts, p.price, m.slug, m.grp, m.category,
             case when m.start_ts is null then 'unknown' when e.ts < m.start_ts then 'before'
                  when e.ts <= m.start_ts + 10800 then 'in_play' else 'late' end timing,
             case e.outcome when 0 then pay0 else pay1 end payout,
             case m.category {rates} end fee_rate,
             payout / p.price - 1 - fee_rate * (1 - p.price) as ret,
             o.opp is not null as opposed
      from entries e join markets m using (market)
      left join p using (market, outcome, ts, wallet)
      left join o on o.list = e.list and o.fold = e.fold and o.win = e.win and o.market = e.market and o.outcome = e.outcome""")


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--data", type=pathlib.Path, required=True)
    a.add_argument("--out", type=pathlib.Path, required=True)
    a.add_argument("--entry-to", type=int, help="sensitivity run: seconds a follower may wait for a price")
    a = a.parse_args()
    cfg = json.loads((HERE / "config.json").read_text())
    cfg["entry_to_s"] = a.entry_to or cfg["entry_to_s"]
    a.out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(a.out / "work.duckdb"))
    con.execute("set preserve_insertion_order=false")
    have = {t for (t,) in con.execute("select table_name from information_schema.tables").fetchall()}
    if "daily" not in have:
        prepare(con, a.data)
        print("prepared", con.execute("select count(*) from daily").fetchone(), flush=True)
    con.execute("create or replace table wallets (fold varchar, wallet ubigint, events bigint, pnl double, buy_usd double, one_sided double, t double, rk bigint)")
    con.execute("create or replace table signals (fold varchar, wallet ubigint, market ubigint, outcome tinyint, ts bigint)")
    con.execute("create or replace table owners (fold varchar, wallet ubigint, owner ubigint)")
    con.execute("create or replace table entries (list varchar, win int, fold varchar, market ubigint, outcome tinyint, level int, ts bigint, wallet ubigint)")
    for fold in cfg["folds"]:
        choose(con, cfg, fold)
        signals(con, cfg, a.data, fold)
        entries(con, cfg, fold)
        print(fold, con.execute("select count(*), count(rk) from wallets where fold = ?", [fold]).fetchone(), flush=True)
    price(con, cfg, a.data)
    con.execute(f"copy (select * from result order by list, window_h, fold, level, ts, slug, outcome) to '{a.out}/entries.parquet' (format parquet, compression zstd)")
    con.execute(f"copy (select * from owners order by all) to '{a.out}/owners.parquet' (format parquet, compression zstd)")
    con.execute(f"copy (select * from wallets order by fold, rk, wallet) to '{a.out}/wallets.parquet' (format parquet, compression zstd)")


if __name__ == "__main__":
    main()
