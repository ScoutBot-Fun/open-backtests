import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        state["held"] += 1
        if close > float(np.mean(bars.close[-20:])) or state["held"] >= 32:
            return 0.0
        return account.position

    if close < float(np.min(bars.low[-49:-1])):
        state["held"] = 0
        return 0.5
    return account.position
