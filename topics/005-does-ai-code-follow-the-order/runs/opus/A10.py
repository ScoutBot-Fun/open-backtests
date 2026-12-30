import math
import numpy as np


def decide(bars, account, state):
    close = float(bars.close[-1])

    if account.position != 0.0:
        last_buy = state["last_buy"]
        if close <= last_buy * 0.97:
            return 0.0
        if account.position < 1.0 and close >= last_buy * 1.015:
            state["last_buy"] = close
            return min(1.0, account.position + 0.25)
        return account.position

    highest = float(np.max(bars.high[-97:-1]))
    if close > highest:
        state["last_buy"] = close
        return 0.25
    return 0.0
