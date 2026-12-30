import math
import numpy as np

LOOKBACK = 48
PAUSE_BARS = 672


def decide(bars, account, state) -> float:
    equity = account.equity
    n = state.get("n", 0) + 1
    state["n"] = n

    brake_bar = state.get("brake_bar")
    if brake_bar is not None:
        if n - brake_bar < PAUSE_BARS:
            return 0.0
        # 672nd bar after the brake: trading resumes with a fresh peak.
        state["brake_bar"] = None
        state["peak"] = equity

    peak = max(state.get("peak", equity), equity)
    state["peak"] = peak
    if equity <= peak * 0.9:
        state["brake_bar"] = n
        return 0.0

    pos = account.position
    if len(bars.close) < LOOKBACK + 1:
        return pos

    price = bars.close[-1]
    if pos != 0.0:
        if price < bars.low[-LOOKBACK - 1:-1].min():
            return 0.0
        return pos

    if price > bars.high[-LOOKBACK - 1:-1].max():
        return 1.0
    return 0.0
