"""Part D: python3 score_d.py prices.csv -> runs/scores_d.json. Same measures as B1 in score.py."""
import json, sys, pathlib, engine as E
from multiprocessing import Pool
P = E.load(sys.argv[1]); H = pathlib.Path(__file__).parent/"runs"
def one(a):
    g = E.run(E.compile_code((H/f"d-{a[0]}"/f"{a[1]}.py").read_text()), P); l = [-t[2] / t[3] for t in g["trades"]]
    return dict(model=a[0], run=a[1], trades=len(l), over2=sum(x > .02 for x in l), worst=max(l)), g
if __name__ == "__main__":
    with Pool(4) as p: out = p.map(one, [(m, n) for m in ("opus", "sonnet", "haiku") for n in (1, 2, 3)])
    kinds = []
    for r, g in out:
        k = next((i for i, x in enumerate(kinds) if E.match(x, g)[0] == 1), None)
        if k is None: kinds.append(g); k = len(kinds) - 1
        r["behaviour"] = k + 1; print(r, "match with first", round(float(E.match(out[0][1], g)[0]), 5))
    (H/"scores_d.json").write_text(json.dumps([r for r, _ in out], indent=1, default=float)); print("distinct behaviours", len(kinds))
