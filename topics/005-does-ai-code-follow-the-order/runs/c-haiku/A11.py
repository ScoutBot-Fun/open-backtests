import math
import numpy as np


def decide(bars, account, state):
    close = bars.close
    fast_now = float(np.mean(close[-20:]))
    slow_now = float(np.mean(close[-100:]))
    fast_prev = float(np.mean(close[-21:-1]))
    slow_prev = float(np.mean(close[-101:-1]))

    cross_up = fast_prev <= slow_prev and fast_now > slow_now
    cross_down = fast_prev >= slow_prev and fast_now < slow_now

    pos = float(account.position)

    if pos == 0.0 or account.entry_price is None:
        # Flat: reset the per-trade "partial sale done" flag and look for the entry.
        state['partial_done'] = False
        if pos == 0.0 and cross_up:
            return 1.0
        return 0.0

    # In a long trade. Trade P&L is measured from the average fill price.
    ret = float(close[-1]) / float(account.entry_price) - 1.0

    # Full exit: 20-bar average crosses below 100-bar average, or trade is down 2% or more.
    if cross_down or ret <= -0.02:
        state['partial_done'] = False
        return 0.0

    # First time the trade is up 3% or more: sell half, keep the rest.
    if not state.get('partial_done', False) and ret >= 0.03:
        state['partial_done'] = True
        return 0.5

    return pos
