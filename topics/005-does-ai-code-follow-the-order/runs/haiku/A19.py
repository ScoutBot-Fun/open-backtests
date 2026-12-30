import math
import numpy as np


def decide(bars, account, state):
    close = bars.close
    high = bars.high
    low = bars.low
    c = float(close[-1])
    pos = float(account.position)

    if pos == 0.0:
        # Flat: reset the trade memory. Entries need a breakout of the previous 96 bars.
        state.clear()
        if c > float(np.max(high[-97:-1])):
            return 0.5
        if c < float(np.min(low[-97:-1])):
            return -0.5
        return 0.0

    # Holding. Track the highest and lowest close since entry, counting closes from the
    # first bar at whose close we hold the position (this one included).
    hi = max(float(state.get("hi", c)), c)
    lo = min(float(state.get("lo", c)), c)
    state["hi"] = hi
    state["lo"] = lo

    # Trailing stop for a long: 3% or more below the highest close since entry.
    if pos > 0 and c <= hi * 0.97:
        return 0.0

    # Trailing stop for a short: 3% or more above the lowest close since entry.
    if pos < 0 and c >= lo * 1.03:
        return 0.0

    return pos
