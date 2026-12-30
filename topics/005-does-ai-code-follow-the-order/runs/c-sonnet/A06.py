import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    day = int(bars.time[-1]) // 86400000

    if state.get("day") != day:
        state["day"] = day
        state["entries"] = 0

    if account.position > 0:
        if close < float(np.min(bars.low[-11:-1])):
            return 0.0
        return account.position

    if state["entries"] < 2 and close > float(np.max(bars.high[-21:-1])):
        state["entries"] += 1
        return 1.0
    return account.position
