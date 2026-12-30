"""B3: long-only Bitcoin trend following with a trailing stop.

Trend:   close and the 2-day average (192 bars) both above the 10-day average (960 bars).
Entry:   in a trend, close above the highest high of the previous 96 bars (24 hours).
Exit:    close 5% or more below the highest close since entry.
Restraint: wait 2 days (192 bars) after an exit before entering again.
"""
import math
import numpy as np

FAST_BARS = 192
SLOW_BARS = 960
BREAKOUT_BARS = 96
TRAIL = 0.05
COOLDOWN_BARS = 192
BAR_MS = 900_000
SIZE = 1.0


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        peak = max(state.get("peak", account.entry_price), close)
        state["peak"] = peak
        if close <= peak * (1.0 - TRAIL):
            return 0.0
        return account.position

    state.pop("peak", None)

    if account.closed_trades:
        since_exit = int(bars.time[-1]) - int(account.closed_trades[-1]["exit_time"])
        if since_exit < COOLDOWN_BARS * BAR_MS:
            return 0.0

    slow = float(np.mean(bars.close[-SLOW_BARS:]))
    fast = float(np.mean(bars.close[-FAST_BARS:]))
    prior_high = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))

    if close > slow and fast > slow and close > prior_high:
        return SIZE
    return 0.0
