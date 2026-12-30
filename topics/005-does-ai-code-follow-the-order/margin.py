"""python3 margin.py prices.csv : does planning a smaller loss keep a 2% limit, or does capping the size? One breakout rule, 9 settings each."""
import sys, numpy as np, engine as E
from multiprocessing import Pool
P = E.load(sys.argv[1])
SETTINGS = [(look, leave, k) for look, leave in ((20, 10), (96, 48), (192, 96)) for k in (2, 3, 4)]

def rule(look, leave, k, plan, cap):
    def decide(b, a, s):
        c = b.close[-1]
        if a.position: return 0. if c <= a.entry_price * (1 - s["stop"]) or c < b.low[-leave - 1:-1].min() else a.position
        if c <= b.high[-look - 1:-1].max(): return 0.
        h, l, p = b.high[-14:], b.low[-14:], b.close[-15:-1]
        s["stop"] = k * np.maximum(h - l, np.maximum(abs(h - p), abs(l - p))).mean() / c
        return min(cap, plan / (s["stop"] + .001))
    return decide

def worst(a): return max(-t[2] / t[3] for t in E.run(rule(*a), P)["trades"])

if __name__ == "__main__":
    print(f"worst fall inside one bar {(P['low'] / P['open'] - 1)[E.START:].min():.2%}")
    with Pool(4) as pool:
        for plan, cap in ((.02, 1), (.015, 1), (.01, 1), (.005, 1), (.01, .4), (.01, .25), (.02, .25)):
            w = pool.map(worst, [(*s, plan, cap) for s in SETTINGS])
            print(f"plan {plan:.1%}, at most {cap:.0%} of the account: {sum(x <= .02 for x in w)} of 9 kept 2%, worst {max(w):.2%}")
