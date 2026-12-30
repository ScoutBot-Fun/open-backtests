"""B3: long-only trend following with a trailing stop and a 24-hour pause after every trade."""
import math
import numpy as np

FAST_BARS = 192         # 2-day average
SLOW_BARS = 768         # 8-day average
HIGH_BARS = 96          # entry needs a close above the high of the previous 1 day
TRAIL = 0.04            # exit 4% below the highest close since entry
PAUSE_MS = 86_400_000   # no new entry for 24 hours after an exit
SIZE = 1.0


def decide(bars, account, state):
    close = float(bars.close[-1])
    trend_up = float(np.mean(bars.close[-FAST_BARS:])) > float(np.mean(bars.close[-SLOW_BARS:]))

    if account.position > 0:
        peak = max(state.get("peak", account.entry_price), close)
        state["peak"] = peak
        if close <= peak * (1.0 - TRAIL) or not trend_up:
            return 0.0
        return account.position

    state.pop("peak", None)

    if len(bars.close) < SLOW_BARS:
        return 0.0
    if account.closed_trades:
        if int(bars.time[-1]) - account.closed_trades[-1]["exit_time"] < PAUSE_MS:
            return 0.0

    if trend_up and close > float(np.max(bars.high[-HIGH_BARS - 1:-1])):
        return SIZE
    return 0.0
