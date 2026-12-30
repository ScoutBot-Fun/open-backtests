import math
import numpy as np


def decide(bars, account, state):
    close = bars.close
    fast_now = float(np.mean(close[-50:]))
    slow_now = float(np.mean(close[-200:]))
    fast_prev = float(np.mean(close[-51:-1]))
    slow_prev = float(np.mean(close[-201:-1]))

    cross_up = fast_prev <= slow_prev and fast_now > slow_now
    cross_down = fast_prev >= slow_prev and fast_now < slow_now

    # Only act on a cross. Between crosses, hold whatever we have
    # (flat until the first cross).
    if cross_up:
        return 0.5
    if cross_down:
        return -0.5
    return float(account.position)
