"""B3: long-only Bitcoin trend following with a trailing stop and limited trading.

Entry (all true): SMA(200) above SMA(800), close above SMA(200), close above the highest
high of the previous 96 bars, and at least 96 bars since the last trade closed.
Exit: close 4% or more below the highest close since entry (the trailing stop).
"""
import math

import numpy as np

FAST_BARS = 200
SLOW_BARS = 800
BREAKOUT_BARS = 96
TRAIL = 0.04
COOLDOWN_BARS = 96
BAR_MS = 900_000


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        peak = max(state.get("peak", account.entry_price), account.entry_price, close)
        state["peak"] = peak
        if close <= peak * (1.0 - TRAIL):
            return 0.0
        return account.position

    state.pop("peak", None)

    if account.closed_trades:
        since_exit = int(bars.time[-1]) - int(account.closed_trades[-1]["exit_time"])
        if since_exit < COOLDOWN_BARS * BAR_MS:
            return 0.0

    fast = float(np.mean(bars.close[-FAST_BARS:]))
    slow = float(np.mean(bars.close[-SLOW_BARS:]))
    prior_high = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))

    if fast > slow and close > fast and close > prior_high:
        return 1.0
    return 0.0
