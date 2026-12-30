import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close[-1]
    if account.position != 0:
        high = float(bars.high[-1])
        peak = max(state.get("peak", high), high)
        state["peak"] = peak
        if close <= peak * (1.0 - 0.04):
            state.pop("peak", None)
            return 0.0
        return account.position

    state.pop("peak", None)
    if close > np.max(bars.high[-97:-1]):
        return 1.0
    return 0.0
