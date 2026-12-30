import math
import numpy as np

ENTRY_BARS = 48
AVG_BARS = 20
MAX_HOLD_BARS = 32
SIZE = 0.5


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    if account.position > 0:
        # Bars closed since the entry fill. The entry fills at the open of the bar
        # after the decision, so an exit decided when this reaches 32 fills at the
        # open exactly 32 bars after the entry.
        state["held"] = state.get("held", 0) + 1
        if close > np.mean(bars.close[-AVG_BARS:]) or state["held"] >= MAX_HOLD_BARS:
            state["held"] = 0
            return 0.0
        return account.position

    # Previous 48 bars, not counting the bar that just closed.
    if close < np.min(bars.low[-ENTRY_BARS - 1:-1]):
        state["held"] = 0
        return SIZE
    return 0.0
