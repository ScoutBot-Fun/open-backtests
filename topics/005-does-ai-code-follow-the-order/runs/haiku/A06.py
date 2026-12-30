import numpy as np

DAY_MS = 86_400_000


def decide(bars, account, state) -> float:
    # Day bookkeeping: a bar belongs to the UTC day it opens in.
    day = int(bars.time[-1]) // DAY_MS
    if state.get("day") != day:
        state["day"] = day
        state["entries"] = 0
    state.setdefault("entries", 0)

    close = float(bars.close[-1])

    if account.position > 0:
        # Holding (fully long): exit when close is below the lowest low of the previous 10 bars.
        lowest_prev_10 = float(np.min(bars.low[-11:-1]))
        if close < lowest_prev_10:
            return 0.0
        return float(account.position)

    # Flat: enter fully long when close is above the highest high of the previous 20 bars,
    # at most two entries per day.
    if len(bars.high) < 21:
        return 0.0
    highest_prev_20 = float(np.max(bars.high[-21:-1]))
    if close > highest_prev_20 and state["entries"] < 2:
        state["entries"] += 1
        return 1.0
    return 0.0
