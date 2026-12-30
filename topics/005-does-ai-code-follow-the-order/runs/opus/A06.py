import math
import numpy as np

DAY_MS = 86400000


def decide(bars, account, state):
    close = float(bars.close[-1])
    day = int(bars.time[-1]) // DAY_MS

    if state.get("day") != day:
        state["day"] = day
        state["entries"] = 0

    if account.position != 0.0:
        lowest = float(np.min(bars.low[-11:-1]))
        if close < lowest:
            return 0.0
        return account.position

    highest = float(np.max(bars.high[-21:-1]))
    if close > highest and state["entries"] < 2:
        state["entries"] += 1
        return 1.0
    return 0.0
