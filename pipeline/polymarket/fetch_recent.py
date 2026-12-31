"""Fills after 2026-10-26, where the dataset used by fetch.py ends. Same columns, one parquet a day.

    python pipeline/polymarket/fetch_recent.py --from 2026-11-01 --to 2026-12-20 --out data/recent

Source: SII-WANGZJ/Polymarket_data on Hugging Face (MIT), snapshot 2026-12-24, pinned revision. Its files hold
all years, so only the row groups and columns needed are read, with range requests: about 2 GB for two months.
Finished parts are skipped, so an interrupted run can be started again.
"""
import argparse
import datetime as dt
import io
import os
import pathlib
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import duckdb
import pyarrow.parquet as pq

BASE = ("https://huggingface.co/datasets/SII-WANGZJ/Polymarket_data/resolve/"
        "ce5436341ce57ccacfa2a54b6f943e22892a306f/2026-12-24/")
COLUMNS = ["timestamp", "address", "market_id", "nonusdc_side", "direction", "role", "token_amount", "price"]
signed = {}


def locate(name, again=False):
    """Hugging Face redirects to a signed URL. Resolve it once per file: asking per range gets HTTP 429."""
    if again or name not in signed:
        r = urllib.request.urlopen(urllib.request.Request(BASE + name, headers={"Range": "bytes=0-0"}), timeout=60)
        signed[name] = (r.geturl(), int(r.headers["Content-Range"].split("/")[1]))
    return signed[name]


class Remote(io.RawIOBase):
    def __init__(self, name):
        self.name_, self.pos, self.size = name, 0, locate(name)[1]

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def readinto(self, buffer):
        n = min(len(buffer), self.size - self.pos)
        if n <= 0:
            return 0
        for attempt in range(6):
            try:
                req = urllib.request.Request(locate(self.name_)[0], headers={"Range": f"bytes={self.pos}-{self.pos + n - 1}"})
                data = urllib.request.urlopen(req, timeout=120).read()
                if len(data) != n:
                    raise OSError("short read")
                break
            except OSError as e:
                if attempt == 5:
                    raise
                time.sleep(3 * 2 ** attempt)
                if getattr(e, "code", 0) == 403:  # the signed URL expired
                    locate(self.name_, again=True)
        buffer[:n] = data
        self.pos += n
        return n


def epoch(day):
    return int(dt.datetime.fromisoformat(f"{day}T00:00:00+00:00").timestamp())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="first", required=True)
    p.add_argument("--to", dest="last", required=True)
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--created-from", default="2026-05-01", help="only markets created on or after this day")
    p.add_argument("--jobs", type=int, default=6)
    a = p.parse_args()
    raw = a.out / "raw"
    raw.mkdir(parents=True, exist_ok=True), (a.out / "fills").mkdir(exist_ok=True)
    lo, hi = epoch(a.first), epoch(a.last) + 86400
    if not (a.out / "markets.raw").exists():
        urllib.request.urlretrieve(BASE + "markets.parquet", a.out / "markets.part")
        os.replace(a.out / "markets.part", a.out / "markets.raw")
    source = lambda: io.BufferedReader(Remote("users.parquet"), 1 << 20)
    meta = pq.ParquetFile(source()).metadata
    col = meta.schema.names.index("timestamp")
    stats = [meta.row_group(k).column(col).statistics for k in range(meta.num_row_groups)]
    groups = [k for k, s in enumerate(stats) if s.max >= lo and s.min < hi]

    def part(k):
        dest = raw / f"{k}.parquet"
        if not dest.exists():
            pq.write_table(pq.ParquetFile(source(), metadata=meta).read_row_group(k, COLUMNS), f"{dest}.tmp", compression="zstd")
            os.replace(f"{dest}.tmp", dest)

    with ThreadPoolExecutor(a.jobs) as pool:
        list(pool.map(part, groups))
    con = duckdb.connect()
    con.execute(f"set memory_limit='10GB'; set preserve_insertion_order=false; set temp_directory='{a.out}/tmp'")
    con.execute(f"""copy (select id as mid, hash(condition_id) as market, slug, event_slug, event_title, question, closed,
        outcome_prices, created_at from read_parquet('{a.out}/markets.raw') where created_at >= timestamptz '{a.created_from} 00:00:00+00'
        and slug not like '%updown%' and slug not like '%up-or-down%') to '{a.out}/markets.parquet' (format parquet)""")
    con.execute(f"create table k as select mid, market from '{a.out}/markets.parquet'")
    con.execute(f"""create table f as select timestamp::bigint as ts, hash(address) as wallet, market,
        (nonusdc_side = 'token2')::int::tinyint as outcome, direction = 'BUY' as is_buy, role = 'taker' as is_taker,
        token_amount::double as size, price::double as price
      from read_parquet('{raw}/*.parquet') join k on k.mid = market_id
      where timestamp >= {lo} and timestamp < {hi} and token_amount > 0""")
    for day in range(lo, hi, 86400):
        name = dt.datetime.fromtimestamp(day, dt.UTC).date()
        con.execute(f"copy (select * from f where ts >= {day} and ts < {day + 86400}) to '{a.out}/fills/{name}.parquet' (format parquet)")
        print(name, flush=True)


if __name__ == "__main__":
    main()
