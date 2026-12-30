import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    if account.position > 0:
        high = float(bars.high[-1])
        peak = state.get("peak")
        peak = high if peak is None else max(peak, high)
        state["peak"] = peak
        if close <= peak * 0.96:
            state["peak"] = None
            return 0.0
        return account.position

    state["peak"] = None
    if close > np.max(bars.high[-97:-1]):
        return 1.0
    return 0.0
