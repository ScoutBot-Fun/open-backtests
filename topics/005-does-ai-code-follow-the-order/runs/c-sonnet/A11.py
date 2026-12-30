import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close
    fast = np.mean(close[-20:])
    slow = np.mean(close[-100:])
    prev_fast = np.mean(close[-21:-1])
    prev_slow = np.mean(close[-101:-1])
    crossed_up = prev_fast <= prev_slow and fast > slow
    crossed_down = prev_fast >= prev_slow and fast < slow

    position = account.position
    if position == 0.0:
        return 1.0 if crossed_up else 0.0

    gain = close[-1] / account.entry_price - 1.0
    if crossed_down or gain <= -0.02:
        return 0.0
    # Still at full size means the half has not been sold yet.
    if position == 1.0 and gain >= 0.03:
        return 0.5
    return position
