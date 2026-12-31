"""python3 fetch_prices.py prices.csv : BTCUSDT 15-minute bars, Jan 2022 to Feb 2023, from Binance's public data, checksums verified."""
import csv, hashlib, io, sys, urllib.request, zipfile
BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/spot/monthly/klines/BTCUSDT/15m/"
MONTHS = [f"2022-{m:02}" for m in range(1, 13)] + ["2023-01", "2023-02"]

def get(name):
    with urllib.request.urlopen(BASE + name, timeout=60) as r: return r.read()

def main(path):
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n"); out.writerow(["open_time", "open", "high", "low", "close", "volume"])
        for month in MONTHS:
            name = f"BTCUSDT-15m-{month}.zip"; raw = get(name)
            assert hashlib.sha256(raw).hexdigest() == get(name + ".CHECKSUM").decode().split()[0], f"{name}: checksum differs"
            with zipfile.ZipFile(io.BytesIO(raw)) as z: text = z.read(z.namelist()[0]).decode()
            out.writerows(row[:6] for row in csv.reader(text.splitlines()) if row[0].isdigit())

if __name__ == "__main__": main(sys.argv[1])
