import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position == 0.0:
        state["held"] = 0
        state["armed"] = False
        prior_high = float(np.max(bars.high[-97:-1]))
        if close > prior_high:
            return 1.0
        return 0.0

    state["held"] = state.get("held", 0) + 1
    entry = account.entry_price

    if close >= entry * 1.02:
        state["armed"] = True

    if close <= entry * 0.98:
        return 0.0
    if state.get("armed", False) and close <= entry:
        return 0.0
    if state["held"] >= 192:
        return 0.0
    return account.position
