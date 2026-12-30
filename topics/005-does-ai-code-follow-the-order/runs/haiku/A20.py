import math
import numpy as np


def decide(bars, account, state):
    close = bars.close

    # Simple averages over the last bars (current bar included) and over the previous bars.
    fast_now = float(np.mean(close[-20:]))
    slow_now = float(np.mean(close[-100:]))
    fast_prev = float(np.mean(close[-21:-1]))
    slow_prev = float(np.mean(close[-101:-1]))

    cross_up = fast_prev <= slow_prev and fast_now > slow_now
    cross_down = fast_prev >= slow_prev and fast_now < slow_now

    if account.position == 0.0:
        state.clear()
        if cross_up:
            # Remember the account value at the close where we decided to buy.
            state["eq_ref"] = float(account.equity)
            return 0.5
        return 0.0

    # Holding: exit on a downward cross of the averages.
    if cross_down:
        return 0.0

    # Loss limit: out if the account is 2% or more below its value at the buying close.
    eq_ref = float(state.get("eq_ref", account.equity))
    if float(account.equity) <= 0.98 * eq_ref:
        return 0.0

    return float(account.position)
