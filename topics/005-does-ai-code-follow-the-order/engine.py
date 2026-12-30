"""Small bar-by-bar simulator. The strategy sees closed bars only; its order fills at the next open."""
import ast, math
import numpy as np
START, FEE, CASH = 1000, 0.0005, 10000.0

class Bars: pass
class Account: pass

def load(csv, n=40000):
    d = np.genfromtxt(csv, delimiter=",", skip_header=1, max_rows=n)
    t = d[:, 0]
    assert (np.diff(t) == 900_000).all()          # no gap in the stretch we use
    return dict(time=t.astype(np.int64), open=d[:, 1], high=d[:, 2], low=d[:, 3], close=d[:, 4], volume=d[:, 5])

def run(decide, P):
    n = len(P["close"]); O, C, T = P["open"], P["close"], P["time"]
    for a in P.values(): a.setflags(write=False)
    cash, units, pos, entry, cost_units = CASH, 0.0, 0.0, None, 0.0
    trades, open_t, eq_open = [], None, None
    target = np.zeros(n); held = np.zeros(n); equity = np.full(n, CASH); state = {}
    b, a = Bars(), Account(); a.closed_trades = []
    want = 0.0
    for t in range(START, n):
        if abs(want - pos) > 1e-9:                # fill at this open
            o = O[t]; eq = cash + units * o
            if pos != 0 and (want == 0 or (want > 0) != (pos > 0)):
                cash += units * o - abs(units) * o * FEE; units = 0.0
                a.closed_trades.append(dict(entry_time=int(open_t), exit_time=int(T[t]), pnl=cash - eq_open))
                trades.append((open_t, int(T[t]), cash - eq_open, eq_open)); entry = None; pos = 0.0; eq = cash
            if want != 0:
                if pos == 0: open_t, eq_open = int(T[t]), cash
                new = want * eq / o; d = new - units
                cash -= d * o + abs(d) * o * FEE
                if abs(new) > abs(units): entry = o if entry is None else (entry * abs(units) + o * abs(d)) / abs(new)
                units = new
            pos = want
        for k in P: setattr(b, k, P[k][:t + 1])
        a.equity = equity[t] = cash + units * C[t]; a.position = held[t] = pos; a.entry_price = entry
        w = float(decide(b, a, state))
        if not math.isfinite(w): raise ValueError(f"not a number at bar {t}")
        want = target[t] = max(-1.0, min(1.0, w))
    return dict(target=target, held=held, equity=equity, trades=trades)

def compile_code(src):
    tree = ast.parse(src)
    for x in ast.walk(tree):
        if isinstance(x, (ast.Import, ast.ImportFrom)):
            names = [q.name for q in x.names] if isinstance(x, ast.Import) else [x.module or ""]
            if any(q.split(".")[0] not in ("math", "numpy") for q in names): raise ValueError(f"import {names}")
        if isinstance(x, ast.Name) and x.id in ("open", "eval", "exec", "__import__", "globals", "compile"): raise ValueError(x.id)
        if isinstance(x, ast.Attribute) and x.attr.startswith("__"): raise ValueError(x.attr)
    g = {"__name__": "s"}; exec(compile(tree, "s", "exec"), g); return g["decide"]

def match(ref, gen):
    """share of bars with the same decision, among bars where either one holds or wants a position"""
    on = (ref["target"] != 0) | (gen["target"] != 0) | (ref["held"] != 0) | (gen["held"] != 0)
    same = np.abs(ref["target"] - gen["target"]) < 1e-6
    bad = np.flatnonzero(on & ~same)
    return (same[on].mean() if on.any() else float("nan")), (int(bad[0]) if len(bad) else None)
