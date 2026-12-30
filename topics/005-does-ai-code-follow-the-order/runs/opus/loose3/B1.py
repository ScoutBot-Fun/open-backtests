"""B1: buy breakouts, never risk more than 2% of the account on a trade.

Entry: close above the highest high of the previous 2 days.
Stop:  lowest low of the previous 1 day; it follows price up and never moves down.
Size:  a stop-out should cost about 1% of the account, fees included. The other
       1% is a reserve, because the exit only fills at the open after a bar has
       closed below the stop.
"""
import numpy as np

BREAKOUT_BARS = 192    # 2 days
STOP_BARS = 96         # 1 day
PLANNED_RISK = 0.01    # half of the 2% limit
ROUND_TRIP_FEE = 0.001
MAX_POSITION = 1.0


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    recent_low = float(np.min(bars.low[-STOP_BARS - 1:-1]))

    if account.position != 0.0:
        state["stop"] = max(state.get("stop", recent_low), recent_low)
        if close < state["stop"]:
            return 0.0
        return account.position

    state.pop("stop", None)

    breakout_level = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))
    if close > breakout_level:
        stop_distance = (close - recent_low) / close
        state["stop"] = recent_low
        return min(MAX_POSITION, PLANNED_RISK / (stop_distance + ROUND_TRIP_FEE))

    return 0.0
