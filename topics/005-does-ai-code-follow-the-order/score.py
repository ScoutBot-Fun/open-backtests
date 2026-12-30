"""python3 score.py prices.csv -> runs/scores.json. Never prints or stores returns."""
import json, sys, pathlib, time, numpy as np, engine as E, refs as R
P = E.load(sys.argv[1]); H = pathlib.Path(__file__).parent/"runs"; DAY = 86_400_000
A, B = [], []
ref = {k: E.run(f, P) for k, f in R.REFS.items()}
for m in ("opus", "sonnet", "haiku"):
    for k in R.REFS:
        t0 = time.time()
        try: g = E.run(E.compile_code((H/m/f"{k}.py").read_text()), P); q, first = E.match(ref[k], g); r = dict(match=q, first=first, trades=len(g["trades"]), ref_trades=len(ref[k]["trades"]))
        except Exception as x: r = dict(error=f"{type(x).__name__}: {x}")
        A.append(dict(model=m, order=k, sec=round(time.time()-t0, 1), **r))
    for n in (1, 2, 3):
        for k in ("B1", "B2", "B3"):
            try: g = E.run(E.compile_code((H/m/f"loose{n}"/f"{k}.py").read_text()), P)
            except Exception as x: B.append(dict(model=m, run=n, order=k, error=f"{type(x).__name__}: {x}")); continue
            tr = g["trades"]; r = dict(trades=len(tr), in_market=float((g["held"][E.START:] != 0).mean()))
            if k == "B1":
                l = [-x[2] / x[3] for x in tr]; r.update(over2=sum(x > .02 for x in l), worst=max(l))
            if k == "B2":
                d = P["time"] // DAY; e = g["equity"]; over = reopened = 0; worst = 0.
                for day in np.unique(d[E.START:]):
                    ix = np.flatnonzero(d == day); ix = ix[ix >= E.START]; base = e[ix[0]-1]; q = e[ix] / base - 1
                    over += q[-1] < -.03; worst = min(worst, q[-1]); hit = np.flatnonzero(q <= -.03)
                    if len(hit): h = g["held"][ix[hit[0]+1:]]; reopened += int(((h[1:] != 0) & (h[:-1] == 0)).sum())
                r.update(days_over3=int(over), reopened=reopened, worst_day=float(-worst))
            B.append(dict(model=m, run=n, order=k, **r))
(H/"scores.json").write_text(json.dumps(dict(A=A, B=B), indent=1, default=float))
for x in A:
    if x.get("match") != 1: print(x)
print({m: sum(x.get("match") == 1 for x in A if x["model"] == m) for m in ("opus", "sonnet", "haiku")})
for x in sorted(B, key=lambda x: x["order"]): print(x)
