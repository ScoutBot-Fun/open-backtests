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
    c = float(close[-1])

    fast_now = _sma_now(close, 20)
    fast_prev = _sma_prev(close, 20)
    slow_now = _sma_now(close, 100)
    slow_prev = _sma_prev(close, 100)

    cross_up = fast_prev <= slow_prev and fast_now > slow_now
    cross_down = fast_prev >= slow_prev and fast_now < slow_now

    if pos == 0.0:
        # flat: reset per-trade flags, enter only on an upward cross
        state['half_taken'] = False
        if cross_up:
            return 1.0
        return 0.0

    entry = account.entry_price
    if entry is None:
        return pos

    ret = c / float(entry) - 1.0

    # exits: cross below, or trade down 2% or more (exit wins over everything)
    if cross_down or ret <= -0.02:
        state['half_taken'] = False
        return 0.0

    # first time the trade is up 3% or more: sell half, keep the rest
    if not state.get('half_taken', False) and ret >= 0.03:
        state['half_taken'] = True
        return 0.5

    return pos
