import numpy as np


def decide(bars, account, state):
    close = float(bars.close[-1])
    pos = account.position

    if pos > 0.0:
        best = max(state.get("best", close), close)
        state["best"] = best
        if close <= best * 0.97:
            return 0.0
        return pos

    if pos < 0.0:
        best = min(state.get("best", close), close)
        state["best"] = best
        if close >= best * 1.03:
            return 0.0
        return pos

    state.pop("best", None)
    if len(bars.close) < 97:
        return 0.0
    if close > float(np.max(bars.high[-97:-1])):
        return 0.5
    if close < float(np.min(bars.low[-97:-1])):
        return -0.5
    return 0.0
