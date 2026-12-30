"""python3 reproduce.py : fetch the prices from Binance, run all 156 programs again, compare with the stored scores. Needs numpy. About two minutes."""
import json, pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; RUNS = HERE / "runs"
FILES = ["scores.json", "scores_c.json", "scores_d.json"]

def same(a, b):
    if isinstance(a, dict): return isinstance(b, dict) and a.keys() == b.keys() and all(same(a[k], b[k]) for k in a if k != "sec")  # sec: how long a run took
    if isinstance(a, list): return isinstance(b, list) and len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) or isinstance(b, float): return a == b or abs(a - b) < 1e-9 or (a != a and b != b)
    return a == b

def go(script, *args):
    print("running", script, flush=True)
    return subprocess.run([sys.executable, str(HERE / script), *args], check=True, capture_output=True, text=True).stdout

if __name__ == "__main__":
    before = {f: (RUNS / f).read_text() for f in FILES}; margin = (RUNS / "margin.txt").read_text()
    with tempfile.TemporaryDirectory() as d:
        prices = d + "/prices.csv"; go("fetch_prices.py", prices)
        try:
            for s in ("score.py", "score_c.py", "score_d.py"): go(s, prices)
            ok = {f: same(json.loads(before[f]), json.loads((RUNS / f).read_text())) for f in FILES}
        finally:
            for f in FILES: (RUNS / f).write_text(before[f])
        ok["margin.txt"] = go("margin.py", prices).split() == margin.split()
    for f, good in ok.items(): print("same" if good else "DIFFERENT", f)
    sys.exit(not all(ok.values()))
