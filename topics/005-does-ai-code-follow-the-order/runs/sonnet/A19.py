import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    position = account.position

    if position == 0.0:
        state.pop("best", None)
        if close > float(np.max(bars.high[-97:-1])):
            return 0.5
        if close < float(np.min(bars.low[-97:-1])):
            return -0.5
        return 0.0

    best = state.get("best")

    if position > 0.0:
        best = close if best is None else max(best, close)
        state["best"] = best
        if close <= best * 0.97:
            return 0.0
        return position

    best = close if best is None else min(best, close)
    state["best"] = best
    if close >= best * 1.03:
        return 0.0
    return position
