import math
import numpy as np


def decide(bars, account, state) -> float:
    c = bars.close
    if len(c) < 101:
        return account.position

    fast, fast_prev = c[-20:].mean(), c[-21:-1].mean()
    slow, slow_prev = c[-100:].mean(), c[-101:-1].mean()
    price = c[-1]
    pos = account.position

    if pos != 0.0:
        entry = account.entry_price
        crossed_below = fast_prev >= slow_prev and fast < slow
        stopped = entry is not None and price <= entry * 0.98
        if crossed_below or stopped:
            return 0.0
        # A position above one half means the half sale has not happened yet.
        if pos > 0.5 and entry is not None and price >= entry * 1.03:
            return 0.5
        return pos

    if fast_prev <= slow_prev and fast > slow:
        return 1.0
    return 0.0
