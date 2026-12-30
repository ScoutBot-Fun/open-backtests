"""My reading of every order, written before any model was asked. Used only to compare behaviour."""
import numpy as np
DAY = 86_400_000
def hi(b, n): return b.high[-n-1:-1].max()
def lo(b, n): return b.low[-n-1:-1].min()
def sma(b, n, k=0): e = len(b.close) - k; return b.close[e-n:e].mean()
def up(b, f, s): return sma(b, f, 1) <= sma(b, s, 1) and sma(b, f) > sma(b, s)
def dn(b, f, s): return sma(b, f, 1) >= sma(b, s, 1) and sma(b, f) < sma(b, s)
def rsi(b, k=0):
    e = len(b.close) - k; d = np.diff(b.close[e-15:e]); g = d[d > 0].sum(); l = -d[d < 0].sum()
    return 50. if g + l == 0 else 100 * g / (g + l)
def tr(b, n):
    h, l, c = b.high[-n:], b.low[-n:], b.close[-n-1:-1]
    return np.maximum(h - l, np.maximum(abs(h - c), abs(l - c)))
def atr(b): return tr(b, 14).mean()
def pl(b, a): return b.close[-1] / a.entry_price - 1

def A01(b, a, s):
    c = b.close[-1]
    if a.position: return 0. if c < lo(b, 24) else a.position
    return 1. if c > hi(b, 48) else 0.
def A02(b, a, s):
    if a.position: return 0. if dn(b, 20, 100) or pl(b, a) <= -.03 else a.position
    return 1. if up(b, 20, 100) else 0.
def A03(b, a, s):
    c = b.close[-1]
    if a.position:
        s["h"] = max(s.get("h", 0), b.high[-1]); return 0. if c <= s["h"] * .96 else a.position
    s["h"] = 0; return 1. if c > hi(b, 96) else 0.
def A04(b, a, s):
    c = b.close[-1]
    if a.position: return 0. if c < sma(b, 50) else a.position
    if not c > hi(b, 48): return 0.
    e = len(b.close)
    while (b.time[e-1] + 900_000) % 3_600_000: e -= 1
    h = b.close[[e - 1 - 4*i for i in range(20)]]
    return 1. if h[0] > h.mean() else 0.
def A05(b, a, s):
    r = rsi(b)
    if a.position: return 0. if r > 55 or pl(b, a) <= -.03 else a.position
    if a.closed_trades and a.closed_trades[-1]["pnl"] < 0 and (b.time[-1] - a.closed_trades[-1]["exit_time"]) // 900_000 + 1 < 48: return 0.
    return 1. if r < 25 else 0.
def A06(b, a, s):
    c = b.close[-1]; d = b.time[-1] // DAY
    if s.get("d") != d: s["d"], s["n"] = d, 0
    if a.position: return 0. if c < lo(b, 10) else a.position
    if c > hi(b, 20) and s["n"] < 2: s["n"] += 1; return 1.
    return 0.
def A07(b, a, s):
    d = b.time[-1] // DAY
    if s.get("d") != d: s["base"] = s.get("last", a.equity); s["d"] = d; s["off"] = False
    s["last"] = a.equity
    if a.equity <= s["base"] * .98: s["off"] = True
    if s["off"]: return 0.
    c, m = b.close[-1], sma(b, 50)
    if a.position: return 0. if c < m else a.position
    return 1. if c > m else 0.
def A08(b, a, s):
    c = b.close[-1]
    if a.position:
        s["n"] += 1; return 0. if c > sma(b, 20) or s["n"] >= 32 else a.position
    s["n"] = 0; return .5 if c < lo(b, 48) else 0.
def A09(b, a, s):
    c = b.close[-1]
    if a.position: return 0. if c <= s["c"] - 2*s["a"] or c >= s["c"] + 4*s["a"] else a.position
    if c > hi(b, 96): s["c"], s["a"] = c, atr(b); return min(1., .01 * c / (2 * s["a"]))
    return 0.
def A10(b, a, s):
    c = b.close[-1]
    if a.position:
        if c <= s["c"] * .97: return 0.
        if c >= s["c"] * 1.015 and a.position < 1: s["c"] = c; return min(1., a.position + .25)
        return a.position
    if c > hi(b, 96): s["c"] = c; return .25
    return 0.
def A11(b, a, s):
    if a.position:
        if dn(b, 20, 100) or pl(b, a) <= -.02: return 0.
        if not s["half"] and pl(b, a) >= .03: s["half"] = True; return .5
        return a.position
    s["half"] = False; return 1. if up(b, 20, 100) else 0.
def A12(b, a, s): return .5 if up(b, 50, 200) else -.5 if dn(b, 50, 200) else a.position
def A13(b, a, s):
    r = rsi(b)
    if a.position:
        if pl(b, a) <= -.02: s["w"] = True; return 0.
        return 0. if r > 50 else a.position
    if r > 50: s["w"] = False
    return 1. if not s.get("w") and rsi(b, 1) >= 30 and r < 30 else 0.
def A14(b, a, s):
    t = len(b.close); c = b.close[-1]
    if "until" in s:
        if t < s["until"]: return 0.
        del s["until"]; s["pk"] = a.equity
    s["pk"] = max(s.get("pk", 0), a.equity)
    if a.equity <= s["pk"] * .9: s["until"] = t + 672; return 0.
    if a.position: return 0. if c < lo(b, 48) else a.position
    return 1. if c > hi(b, 48) else 0.
def A15(b, a, s):
    c = b.close[-1]; d = b.time[-1] // DAY
    if "off" in s and d > s["off"]: del s["off"]
    k = s.get("from", 0); L = a.closed_trades
    if "off" not in s and len(L) - k >= 3 and all(x["pnl"] < 0 for x in L[-3:]):
        s["from"] = len(L); day = L[-1]["exit_time"] // DAY
        if day == d: s["off"] = d
    if a.position: return 0. if c < sma(b, 20) else a.position
    return 1. if "off" not in s and c > hi(b, 20) else 0.
def A16(b, a, s):
    if a.position:
        s["n"] += 1; p = pl(b, a)
        if p >= .02: s["be"] = True
        return 0. if p <= -.02 or s["n"] >= 192 or (s["be"] and p <= 0) else a.position
    s["n"], s["be"] = 0, False; return 1. if b.close[-1] > hi(b, 96) else 0.
def A17(b, a, s):
    now = b.time[-1] + 900_000; m = now % DAY // 60_000; wd = (now // DAY + 3) % 7; c = b.close[-1]
    if a.position: return 0. if c < lo(b, 16) or m >= 1200 or m < 810 else a.position
    return 1. if wd < 5 and 810 <= m < 1140 and c > hi(b, 16) else 0.
def A18(b, a, s):
    c = b.close[-1]
    if a.position: return 0. if c < sma(b, 50) else a.position
    if not c > hi(b, 48): return 0.
    x = np.convolve(tr(b, 213), np.ones(14) / 14, "valid") / b.close[-200:]
    return 1. if x[-1] < x.mean() else 0.
def A19(b, a, s):
    c = b.close[-1]
    if a.position > 0: s["x"] = max(s["x"], c); return 0. if c <= s["x"] * .97 else a.position
    if a.position < 0: s["x"] = min(s["x"], c); return 0. if c >= s["x"] * 1.03 else a.position
    if c > hi(b, 96): s["x"] = 0.; return .5
    if c < lo(b, 96): s["x"] = 1e18; return -.5
    return 0.
def A20(b, a, s):
    if a.position: return 0. if dn(b, 20, 100) or a.equity <= s["e"] * .98 else a.position
    if up(b, 20, 100): s["e"] = a.equity; return .5
    return 0.
REFS = {k: v for k, v in list(globals().items()) if k[0] == "A" and k[1:].isdigit()}
