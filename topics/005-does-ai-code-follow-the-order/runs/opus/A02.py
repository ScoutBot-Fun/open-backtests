import math
import numpy as np

STOP = 0.03


def _mean(values):
    # Exactly rounded sum, so equal averages really compare as equal.
    return math.fsum(values.tolist()) / len(values)


def decide(bars, account, state) -> float:
    c = bars.close
    fast_now, slow_now = _mean(c[-20:]), _mean(c[-100:])
    fast_prev, slow_prev = _mean(c[-21:-1]), _mean(c[-101:-1])

    if account.position > 0:
        crossed_below = fast_prev >= slow_prev and fast_now < slow_now
        stopped = c[-1] <= account.entry_price * (1.0 - STOP)
        if crossed_below or stopped:
            return 0.0
        return account.position

    if fast_prev <= slow_prev and fast_now > slow_now:
        return 1.0
    return 0.0
