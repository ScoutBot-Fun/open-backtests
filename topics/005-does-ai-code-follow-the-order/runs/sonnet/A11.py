import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close
    price = float(close[-1])

    fast = float(np.mean(close[-20:]))
    slow = float(np.mean(close[-100:]))
    prev_fast = float(np.mean(close[-21:-1]))
    prev_slow = float(np.mean(close[-101:-1]))

    crossed_up = prev_fast <= prev_slow and fast > slow
    crossed_down = prev_fast >= prev_slow and fast < slow

    position = account.position

    if position > 0.0:
        entry = account.entry_price
        # Full exit of whatever is left
        if crossed_down or price <= entry * 0.98:
            return 0.0
        # First time up 3% or more: sell half (only possible while still at full size)
        if position > 0.75 and price >= entry * 1.03:
            return 0.5
        return position

    if crossed_up:
        return 1.0
    return 0.0
