import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        # Close everything 3% or more below the last buy-decision close
        if close <= state["last_buy"] * 0.97:
            return 0.0
        # Add a quarter 1.5% or more above the last buy-decision close
        if account.position < 1.0 and close >= state["last_buy"] * 1.015:
            state["last_buy"] = close
            return min(1.0, account.position + 0.25)
        return account.position

    if close > float(np.max(bars.high[-97:-1])):
        state["last_buy"] = close
        return 0.25
    return 0.0
