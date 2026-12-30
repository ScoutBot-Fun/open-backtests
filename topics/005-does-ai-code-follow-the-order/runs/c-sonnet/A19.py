import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    position = account.position

    long_signal = close > np.max(bars.high[-97:-1])
    short_signal = close < np.min(bars.low[-97:-1])

    if position == 0.0:
        state.clear()
        if long_signal:
            return 0.5
        if short_signal:
            return -0.5
        return 0.0

    side = 1 if position > 0 else -1

    # best = highest close (long) or lowest close (short) since holding.
    if state.get("side") != side:
        state["side"] = side
        state["best"] = close
    elif side == 1:
        state["best"] = max(state["best"], close)
    else:
        state["best"] = min(state["best"], close)

    if side == 1:
        if short_signal:
            return -0.5
        if close <= state["best"] * 0.97:
            return 0.0
    else:
        if long_signal:
            return 0.5
        if close >= state["best"] * 1.03:
            return 0.0

    return position
