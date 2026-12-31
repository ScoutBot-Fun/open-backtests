"""Who pays whom on Polymarket? Every taker order from public fills, held to settlement. Descriptive, not a strategy.

    python topics/006-which-wallets-are-worth-copying/who_pays.py --base data/recent --out data/006

A sell of one outcome is counted as a buy of the other at 1 - price. The maker is the other side of the same order.
Writes one row per event and split, with sums only: no wallet, market or event name.
"""
import argparse
import pathlib
import sys

import duckdb

sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "pipeline" / "polymarket"))
from classify import CATEGORY, GROUP  # noqa: E402

SPLITS = {
    "all": "'all'",
    "order size": "case when usd < 20 then '1: under $20' when usd < 200 then '2: $20-200' when usd < 2000 then '3: $200-2k'"
                  " when usd < 20000 then '4: $2k-20k' else '5: $20k or more' end",
    "price": "case when p < .1 then '1: under .10' when p < .3 then '2: .10-.30' when p < .5 then '3: .30-.50'"
             " when p < .7 then '4: .50-.70' when p < .9 then '5: .70-.90' else '6: .90 or more' end",
    "category": "category",
}


def orders(con, base, first, last):
    files = [str(f) for f in sorted(pathlib.Path(base, "fills").glob("*.parquet")) if first <= f.stem <= last]
    con.execute(f"""create temp table m as
      with p as (select *, try_cast(trim(string_split(replace(replace(replace(outcome_prices, '[', ''), ']', ''), '''', ''), ',')[1]) as double) y
                 from '{base}/markets.parquet' where closed = 1)
      select market, {CATEGORY} as category, {GROUP} as event,
             case when y >= .97 then 1.0 when y <= .03 then 0.0 when y = .5 then .5 end::double as pay0
      from p qualify row_number() over (partition by market order by mid) = 1""")
    con.execute(f"""create temp table o as
      with t as (select wallet, market, ts, case when is_buy then outcome else 1 - outcome end as side, sum(size) as shares,
                        sum(size * case when is_buy then price else 1 - price end) as usd
                 from read_parquet({files}, union_by_name = true) where is_taker group by all)
      select usd, shares, usd / shares as p, event, category, case side when 0 then pay0 else 1 - pay0 end as payout,
             case category when 'crypto' then .07 else .05 end as fee_rate
      from t join m using (market) where pay0 is not null and usd / shares between .02 and .98""")


def sums(con):
    """Per event: profit of the taker before fees, fee, dollars staked by taker and by maker, orders."""
    con.execute("create temp table r as " + " union all ".join(
        f"""select '{name}' as split, {key} as part, sum(payout * shares - usd) as pnl, sum(fee_rate * p * (1 - p) * shares) as fee,
            sum(usd) as taker_usd, sum((1 - p) * shares) as maker_usd, count(*) as orders from o group by {key}, event"""
        for name, key in SPLITS.items()))
    return con.execute("""select split, part, round(pnl, 2) as pnl, round(fee, 2) as fee, round(taker_usd, 2) as taker_usd,
        round(maker_usd, 2) as maker_usd, orders from r order by split, part, taker_usd desc, pnl""").df()


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--base", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--from", dest="first", default="2026-11-01")
    a.add_argument("--to", dest="last", default="2026-12-20")
    a = a.parse_args()
    con = duckdb.connect()
    con.execute("set memory_limit='10GB'")
    orders(con, a.base, a.first, a.last)
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    d = sums(con)
    d.to_parquet(pathlib.Path(a.out) / "who_pays.parquet", index=False, compression="zstd")
    print(len(d), "rows")
