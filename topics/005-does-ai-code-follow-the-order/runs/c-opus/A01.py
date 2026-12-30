import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close[-1]
    if account.position > 0:
        # Previous 24 bars, not counting the one that just closed.
        if close < np.min(bars.low[-25:-1]):
            return 0.0
        return account.position
    # Previous 48 bars, not counting the one that just closed.
    if close > np.max(bars.high[-49:-1]):
        return 1.0
    return 0.0
