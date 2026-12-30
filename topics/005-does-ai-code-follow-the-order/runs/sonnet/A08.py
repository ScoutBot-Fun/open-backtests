import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        # The first bar at whose close the position is held counts as bar 1
        state["held"] = state.get("held", 0) + 1
        sma = float(np.mean(bars.close[-20:]))
        if close > sma or state["held"] >= 32:
            state["held"] = 0
            return 0.0
        return account.position

    state["held"] = 0
    # Buy with half the account below the lowest low of the previous 48 bars
    if close < float(np.min(bars.low[-49:-1])):
        return 0.5
    return 0.0
