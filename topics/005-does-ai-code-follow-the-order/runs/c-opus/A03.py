import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    if account.position > 0:
        # The first call with a position is the close of the fill bar, so its
        # high is the first one counted.
        peak = max(state.get("peak", -math.inf), float(bars.high[-1]))
        state["peak"] = peak
        if close <= peak * 0.96:
            return 0.0
        return account.position

    state.pop("peak", None)
    if close > np.max(bars.high[-97:-1]):
        return 1.0
    return 0.0
