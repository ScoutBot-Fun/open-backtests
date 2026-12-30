import math
import numpy as np

ENTRY_BARS = 96
STEP = 0.25
ADD_RISE = 0.015
EXIT_DROP = 0.03


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        last_buy = state["last_buy_close"]
        if close <= last_buy * (1.0 - EXIT_DROP):
            return 0.0
        if account.position < 1.0 and close >= last_buy * (1.0 + ADD_RISE):
            state["last_buy_close"] = close
            return min(1.0, account.position + STEP)
        return account.position

    # Previous 96 bars, not counting the bar that just closed.
    if close > np.max(bars.high[-ENTRY_BARS - 1:-1]):
        state["last_buy_close"] = close
        return STEP
    return 0.0
