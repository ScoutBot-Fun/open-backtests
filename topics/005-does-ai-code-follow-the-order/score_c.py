"""Part C: python3 score_c.py prices.csv -> runs/scores_c.json"""
import json, sys, pathlib, engine as E, refs as R
from multiprocessing import Pool
P = E.load(sys.argv[1]); H = pathlib.Path(__file__).parent/"runs"
def one(a):
    m, k = a
    try: g = E.run(E.compile_code((H/f"c-{m}"/f"{k}.py").read_text()), P)
    except Exception as x: return dict(model=m, order=k, error=f"{type(x).__name__}: {x}")
    r = E.run(R.REFS[k], P); q, f = E.match(r, g)
    return dict(model=m, order=k, match=q, first=f, trades=len(g["trades"]), ref_trades=len(r["trades"]))
if __name__ == "__main__":
    with Pool(4) as p: C = p.map(one, [(m, k) for k in R.REFS for m in ("opus", "sonnet", "haiku")])
    (H/"scores_c.json").write_text(json.dumps(C, indent=1, default=float))
    for x in C:
        if x.get("match") != 1: print(x["model"], x["order"], x.get("error") or f"{x['match']:.3f} first {x['first']} trades {x['trades']} vs {x['ref_trades']}")
    print({m: sum(x.get("match") == 1 for x in C if x["model"] == m) for m in ("opus", "sonnet", "haiku")})
