import numpy as np


def decide(bars, account, state) -> float:
    # Breakout, long only, fully invested or flat.
    last_close = float(bars.close[-1])

    if account.position > 0:
        # Exit: close below the lowest low of the previous 24 bars (current bar excluded).
        lowest_low_24 = float(np.min(np.asarray(bars.low[-25:-1], dtype=float)))
        if last_close < lowest_low_24:
            return 0.0
        return float(account.position)

    # Flat: enter fully long when close is above the highest high of the previous 48 bars.
    highest_high_48 = float(np.max(np.asarray(bars.high[-49:-1], dtype=float)))
    if last_close > highest_high_48:
        return 1.0
    return float(account.position)
