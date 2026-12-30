"""B3: follow the trend, long only, trailing stop, few trades.

Entry: 2-day average price above the 10-day average, and close above the 2-day
       average. Fully long.
Exit:  close 5% or more below the highest close since entry, or the 2-day
       average falls below the 10-day average.
Trade limit: after any exit, no new entry for 2 days.
"""
import numpy as np

FAST_BARS = 192     # 2 days
SLOW_BARS = 960     # 10 days
TRAIL = 0.05
WAIT_MS = 2 * 86_400_000
POSITION = 1.0


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    fast = float(np.mean(bars.close[-FAST_BARS:]))
    slow = float(np.mean(bars.close[-SLOW_BARS:]))

    if account.position != 0.0:
        peak = max(state.get("peak", account.entry_price), close)
        state["peak"] = peak
        if close <= peak * (1.0 - TRAIL) or fast < slow:
            return 0.0
        return account.position

    state.pop("peak", None)

    if account.closed_trades:
        since_exit = int(bars.time[-1]) - int(account.closed_trades[-1]["exit_time"])
        if since_exit < WAIT_MS:
            return 0.0

    if fast > slow and close > fast:
        return POSITION
    return 0.0
