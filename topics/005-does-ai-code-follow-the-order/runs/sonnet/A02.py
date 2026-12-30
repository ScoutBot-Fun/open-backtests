import math
import numpy as np


def decide(bars, account, state) -> float:
    c = bars.close
    fast = np.mean(c[-20:])
    slow = np.mean(c[-100:])
    prev_fast = np.mean(c[-21:-1])
    prev_slow = np.mean(c[-101:-1])

    if account.position != 0:
        crossed_down = prev_fast >= prev_slow and fast < slow
        stopped = c[-1] <= account.entry_price * (1.0 - 0.03)
        if crossed_down or stopped:
            return 0.0
        return account.position

    if prev_fast <= prev_slow and fast > slow:
        return 1.0
    return 0.0
