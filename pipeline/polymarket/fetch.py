"""Download the pinned public dataset and keep only what a study needs.

    python pipeline/polymarket/fetch.py --from 2026-05-01 --to 2026-10-26 --out data/base

For every day: download the raw file, write a slim parquet, delete the raw file.
Finished days are skipped, so an interrupted run can be started again.
Needs about 10 GB of free disk for the May-October 2026 range; downloads about 55 GB.
"""
import argparse
import datetime as dt
import os
import pathlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import duckdb

REPO = "ieshuaganocry/polymarket-onchain-trades"
REVISION = "fe905c1dc9b62a4ac9a7e22929940beb2114a2b1"
BASE = f"https://huggingface.co/datasets/{REPO}/resolve/{REVISION}/"


def download(name: str, dest: pathlib.Path) -> pathlib.Path:
    if dest.exists():
        return dest
    part = dest.with_suffix(".part")
    for attempt in range(5):
        try:
            with urllib.request.urlopen(BASE + name, timeout=120) as r, open(part, "wb") as f:
                expected = int(r.headers["Content-Length"])
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            if part.stat().st_size != expected:
                raise IOError(f"{name}: got {part.stat().st_size} of {expected} bytes")
            os.replace(part, dest)
            return dest
        except OSError as e:
            if attempt == 4:
                raise
            print("retry", name, e, file=sys.stderr)
            time.sleep(2 ** attempt)


def tokens(out: pathlib.Path, first_day: str) -> None:
    """One row per outcome token of a market created on or after first_day, up/down rounds excluded."""
    dest = out / "tokens.parquet"
    if dest.exists():
        return
    a = download("assets.parquet", out / "assets.raw")
    m = download("markets.parquet", out / "markets.raw")
    con = duckdb.connect()
    con.execute(f"""
      copy (
        select hash(a.asset_id) as token, hash(a.condition_id) as market, a.outcome_index::tinyint as outcome,
               a.resolved_payout as payout, m.slug, m.event_slug, m.event_title, m.question,
               m.created_at::timestamptz::timestamp as created_at,
               m.end_date::timestamptz::timestamp as end_date
        from read_parquet('{a}') a join read_parquet('{m}') m using (condition_id)
        where m.created_at::timestamptz >= timestamptz '{first_day} 00:00:00+00'
          and m.slug not like '%updown%' and m.slug not like '%up-or-down%'
          and a.outcome_index in (0, 1) and len(m.outcomes) = 2
      ) to '{dest}' (format parquet, compression zstd)""")
    n, u = con.execute(f"select count(*), count(distinct token) from '{dest}'").fetchone()
    if n != u:
        raise SystemExit(f"token table is not unique: {n} rows, {u} tokens")
    a.unlink(), m.unlink()


def one_day(day: str, out: pathlib.Path) -> str:
    fills, settled = out / "fills" / f"{day}.parquet", out / "settled" / f"{day}.parquet"
    if fills.exists() and settled.exists():
        return day
    raw = download(f"data/year={day[:4]}/day_{day}.parquet", out / f"{day}.raw")
    con = duckdb.connect()
    con.execute("set threads=2; set memory_limit='3GB'")
    # counterparty is null only on the aggregate taker-order rows, which repeat fills already counted.
    con.execute(f"""
      copy (
        select epoch(r.block_timestamp)::bigint as ts, r.block_number, r.log_index,
               hash(r.wallet_address) as wallet, t.market, t.outcome,
               r.operation_type = 'buy' as is_buy, r.wallet_role = 'taker' as is_taker, r.size, r.price
        from read_parquet('{raw}') r join '{out}/tokens.parquet' t on t.token = hash(r.asset_id)
        where r.event_type = 'trade' and r.counterparty is not null and r.size > 0
      ) to '{fills}.tmp' (format parquet, compression zstd)""")
    con.execute(f"""
      copy (
        select hash(condition_id) as market, min(epoch(block_timestamp)::bigint) as settled_ts
        from read_parquet('{raw}') where event_type = 'settlement' group by 1
      ) to '{settled}.tmp' (format parquet)""")
    os.replace(f"{fills}.tmp", fills)
    os.replace(f"{settled}.tmp", settled)
    raw.unlink()
    return day


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="first", required=True)
    p.add_argument("--to", dest="last", required=True)
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--jobs", type=int, default=2)
    a = p.parse_args()
    for d in ("fills", "settled"):
        (a.out / d).mkdir(parents=True, exist_ok=True)
    tokens(a.out, a.first)
    first, last = dt.date.fromisoformat(a.first), dt.date.fromisoformat(a.last)
    days = [str(first + dt.timedelta(n)) for n in range((last - first).days + 1)]
    with ThreadPoolExecutor(a.jobs) as pool:
        for day in pool.map(lambda d: one_day(d, a.out), days):
            print(day, flush=True)


if __name__ == "__main__":
    main()
