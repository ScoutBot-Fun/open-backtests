import numpy as np

LOOKBACK = 96
SIZE = 0.5
TRAIL = 0.03


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    pos = account.position

    go_long = close > np.max(bars.high[-LOOKBACK - 1:-1])
    go_short = close < np.min(bars.low[-LOOKBACK - 1:-1])

    target = pos
    if pos > 0:
        state["best"] = max(state.get("best", close), close)
        if close <= state["best"] * (1 - TRAIL):
            target = 0.0
    elif pos < 0:
        state["best"] = min(state.get("best", close), close)
        if close >= state["best"] * (1 + TRAIL):
            target = 0.0

    # A breakout against the open position reverses it.
    if go_long and pos <= 0:
        target = SIZE
    elif go_short and pos >= 0:
        target = -SIZE

    if target != pos:
        state.pop("best", None)  # the next position starts its own trail
    return target
