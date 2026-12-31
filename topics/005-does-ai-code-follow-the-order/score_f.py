"""Part F: python3 score_f.py -> runs/scores_f.json. The B1 and part D programs on the newest 40,000 bars (10 Oct 2025 to 30 Nov 2026)."""
import datetime, json, pathlib, sys, tempfile
from multiprocessing import Pool
import engine as E, fetch_prices as F
H = pathlib.Path(__file__).parent/"runs"
MONTHS = [f"2025-{m:02}" for m in range(9, 13)] + [f"2026-{m:02}" for m in range(1, 12)]

def bars(path):
    F.MONTHS = MONTHS; F.main(path)
    rows = pathlib.Path(path).read_text().splitlines()
    # Binance's spot files count microseconds since 2025; the programs expect milliseconds.
    keep = [r.split(",") for r in rows[1:]][-40000:]
    pathlib.Path(path).write_text("\n".join([rows[0]] + [",".join([str(int(r[0]) // 1000)] + r[1:]) for r in keep]) + "\n")

def one(a):
    part, m, n, path = a; P = E.load(path)
    f = H/m/f"loose{n}"/"B1.py" if part == "B1" else H/f"d-{m}"/f"{n}.py"
    l = [-t[2] / t[3] for t in E.run(E.compile_code(f.read_text()), P)["trades"]]
    return dict(part=part, model=m, run=n, trades=len(l), over2=sum(x > .02 for x in l), worst=max(l, default=0.0))

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp() + "/recent.csv"
    if not pathlib.Path(path).exists(): bars(path)
    T = E.load(path)["time"]; day = lambda t: datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    with Pool() as p: out = p.map(one, [(k, m, n, path) for k in ("B1", "D") for m in ("opus", "sonnet", "haiku") for n in (1, 2, 3)], chunksize=1)
    (H/"scores_f.json").write_text(json.dumps(dict(first=day(T[0]), last=day(T[-1]), bars=len(T), rows=out), indent=1, default=float))
    print(day(T[0]), day(T[-1]), len(T)); [print(r) for r in out]
