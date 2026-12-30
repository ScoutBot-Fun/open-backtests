import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    if account.position > 0:
        # Exit: close below the lowest low of the previous 24 bars.
        if close < np.min(bars.low[-25:-1]):
            return 0.0
        return account.position

    # Entry: close above the highest high of the previous 48 bars.
    if close > np.max(bars.high[-49:-1]):
        return 1.0
    return 0.0
