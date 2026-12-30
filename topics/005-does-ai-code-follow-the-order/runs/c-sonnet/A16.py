import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position == 0.0:
        state.clear()
        if close > np.max(bars.high[-97:-1]):
            return 1.0
        return 0.0

    # The first call with an open position is at the close of the entry bar.
    state["held"] = state.get("held", 0) + 1
    entry = account.entry_price

    if close >= entry * 1.02:
        state["armed"] = True

    if state.get("armed", False):
        if close <= entry:
            return 0.0
    elif close <= entry * 0.98:
        return 0.0

    # Deciding after 192 held bars fills at the open 192 bars after the entry.
    if state["held"] >= 192:
        return 0.0

    return account.position
