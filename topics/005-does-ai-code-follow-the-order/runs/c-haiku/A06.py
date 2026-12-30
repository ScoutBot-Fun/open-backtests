import math
import numpy as np

ENTRY_LOOKBACK = 20      # highest high of the previous 20 bars (excludes the current bar)
EXIT_LOOKBACK = 10       # lowest low of the previous 10 bars (excludes the current bar)
MAX_ENTRIES_PER_DAY = 2
MS_PER_DAY = 86400000


def decide(bars, account, state) -> float:
    n = len(bars.close)
    day = int(bars.time[-1]) // MS_PER_DAY
    if state.get("day") != day:
        state["day"] = day
        state["entries_today"] = 0

    close = float(bars.close[-1])
    in_position = abs(account.position) > 1e-12

    if in_position:
        if n < EXIT_LOOKBACK + 1:
            return float(account.position)
        lowest_low = float(np.min(bars.low[-(EXIT_LOOKBACK + 1):-1]))
        if close < lowest_low:
            return 0.0
        return float(account.position)

    if n < ENTRY_LOOKBACK + 1:
        return 0.0
    highest_high = float(np.max(bars.high[-(ENTRY_LOOKBACK + 1):-1]))
    if close > highest_high and state["entries_today"] < MAX_ENTRIES_PER_DAY:
        # the entry counts for the day of the bar on which it is decided
        state["entries_today"] += 1
        return 1.0
    return 0.0
