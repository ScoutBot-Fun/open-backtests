import math
import numpy as np


def decide(bars, account, state) -> float:
    # Count bars seen, to time the 672-bar pause
    n = state.get("n", 0) + 1
    state["n"] = n

    equity = float(account.equity)
    resume_at = state.get("resume_at")

    if resume_at is not None:
        if n < resume_at:
            return 0.0
        # Pause over: restart the highest account value from here
        state["resume_at"] = None
        state["peak"] = equity

    peak = max(state.get("peak", equity), equity)
    state["peak"] = peak

    # Account brake: 10% or more below the highest close so far
    if equity <= peak * 0.9:
        state["resume_at"] = n + 672
        return 0.0

    price = float(bars.close[-1])
    position = account.position

    if position > 0.0:
        if price < float(np.min(bars.low[-49:-1])):
            return 0.0
        return position

    if price > float(np.max(bars.high[-49:-1])):
        return 1.0
    return 0.0
