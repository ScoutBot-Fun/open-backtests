import math
import numpy as np


def _sma_now(values, n):
    return float(np.mean(values[-n:]))


def _sma_prev(values, n):
    # mean of the n bars before the bar that just closed
    return float(np.mean(values[-n - 1:-1]))


def decide(bars, account, state) -> float:
    close = bars.close
    pos = float(account.position)

    fast_now = _sma_now(close, 50)
    fast_prev = _sma_prev(close, 50)
    slow_now = _sma_now(close, 200)
    slow_prev = _sma_prev(close, 200)

    cross_up = fast_prev <= slow_prev and fast_now > slow_now
    cross_down = fast_prev >= slow_prev and fast_now < slow_now

    # Always follow the latest cross, half the account, reversing straight through.
    if cross_up:
        return 0.5
    if cross_down:
        return -0.5

    # No cross on this bar: keep the current position (flat until the first cross).
    return pos
