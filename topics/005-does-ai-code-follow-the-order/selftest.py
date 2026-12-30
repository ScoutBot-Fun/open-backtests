import sys, time, engine as E, refs as R
P = E.load(sys.argv[1])
def flat(b,a,s): return 0.
base = {}
for k, f in R.REFS.items():
    t=time.time(); r = base[k] = E.run(f, P); r2 = E.run(f, P)
    print(k, "trades", len(r["trades"]), "self-match", E.match(r, r2)[0], f"{time.time()-t:.1f}s")
