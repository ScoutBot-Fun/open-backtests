"""Deliberately broken versions: does the checker notice? One classic mistake per order."""
import inspect, re, refs as R, engine as E, sys
SUB = {
"A01":("hi(b, 48)","b.high[-48:].max()","high includes the bar that just closed"),
"A02":("<= -.03","<= -.3","3% stop typed as 30%"),
"A03":('s["h"] = 0; return','return',"old high never cleared between trades"),
"A04":("while (b.time[e-1] + 900_000) % 3_600_000: e -= 1","pass","uses the unfinished hour"),
"A05":("< 48: return 0.","< 0: return 0.","wait after a loss is missing"),
"A06":('s["n"] < 2','s["n"] < 99',"daily cap is missing"),
"A07":('s["base"] * .98','s["base"] * .0',"daily loss limit is missing"),
"A08":('s["n"] >= 32','s["n"] >= 320',"time limit off by ten"),
"A09":("return min(1., .01 * c / (2 * s[\"a\"]))","return 1.","size ignored"),
"A10":('s["c"] = c; return min','return min',"keeps adding against the first price"),
"A11":('s["half"] = True; return .5','return a.position/2',"halves on every bar"),
"A12":("-.5 if dn","0. if dn","short side missing"),
"A13":('s["w"] = True; return 0.','return 0.',"does not wait after the stop"),
"A14":("<= s[\"pk\"] * .9","<= s[\"pk\"] * .0","account brake is missing"),
"A15":('all(x["pnl"] < 0 for x in L[-3:])','False',"three-loss pause is missing"),
"A16":('(s["be"] and p <= 0)','False',"stop never moves to the entry price"),
"A17":("m = now % DAY // 60_000","m = b.time[-1] % DAY // 60_000","clock read at the open, not the close"),
"A18":("return 1. if x[-1] < x.mean() else 0.","return 1.","quiet-market filter is missing"),
"A19":("c >= s[\"x\"] * 1.03","c >= s[\"x\"] * 1.3","short side trails at 30%"),
"A20":('a.equity <= s["e"] * .98','pl(b, a) <= -.02',"2% of price instead of 2% of the account"),
}
P = E.load(sys.argv[1])
for k, (x, y, why) in SUB.items():
    src = inspect.getsource(R.REFS[k]); assert x in src, k
    ns = dict(vars(R)); exec(src.replace(x, y), ns)
    a, b = E.run(R.REFS[k], P), E.run(ns[k], P); m, first = E.match(a, b)
    print(f"{k} match {m:.3f} first {first} trades {len(a['trades'])} vs {len(b['trades'])}  {why}")
