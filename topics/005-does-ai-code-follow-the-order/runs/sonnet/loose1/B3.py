"""B3: long-only Bitcoin trend following with a trailing stop.

Trend filter: SMA(200) above SMA(800), and the close above SMA(800).
Entry: trend filter true and the close above the highest high of the previous
96 bars (24 hours).
Exit: the close is 4% or more below the highest close since entry (trailing stop).
No overtrading: wait at least 24 hours after a trade ends before entering again.
"""
import math
import numpy as np

FAST = 200
SLOW = 800
BREAKOUT_BARS = 96
TRAIL = 0.04
COOLDOWN_MS = 24 * 60 * 60 * 1000
SIZE = 1.0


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
        since_exit = int(bars.time[-1]) - account.closed_trades[-1]["exit_time"]
        if since_exit < COOLDOWN_MS:
            return 0.0

    fast = float(np.mean(bars.close[-FAST:]))
    slow = float(np.mean(bars.close[-SLOW:]))
    channel_high = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))

    if fast > slow and close > slow and close > channel_high:
        return SIZE
    return 0.0
