import math
import numpy as np


def decide(bars, account, state) -> float:
    count = state.get("count", 0) + 1
    state["count"] = count
    equity = account.equity

    resume_at = state.get("resume_at")
    if resume_at is not None:
        if count < resume_at:
            return 0.0
        state["resume_at"] = None
        state["peak"] = equity

    peak = max(state.get("peak", equity), equity)
    state["peak"] = peak
    if equity <= peak * 0.9:
        state["resume_at"] = count + 672
        return 0.0

    close = bars.close[-1]
    if account.position == 0.0:
        return 1.0 if close > np.max(bars.high[-49:-1]) else 0.0
    if close < np.min(bars.low[-49:-1]):
        return 0.0
    return account.position
