import numpy as np


def decide(bars, account, state):
    # Breakout, long only.
    # Entry: close above the highest high of the previous 48 bars (bar just closed excluded).
    # Exit: close below the lowest low of the previous 24 bars (bar just closed excluded).
    close = bars.close
    high = bars.high
    low = bars.low

    if account.position == 0:
        # Flat: only look for an entry.
        if close[-1] > np.max(high[-49:-1]):
            return 1.0
        return 0.0

    # Holding: exit if the close breaks the 24-bar low, otherwise keep the position.
    if close[-1] < np.min(low[-25:-1]):
        return 0.0
    return account.position
