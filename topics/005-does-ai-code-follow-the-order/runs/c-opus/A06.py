import math
import numpy as np

DAY_MS = 86_400_000
ENTRY_BARS = 20
EXIT_BARS = 10
MAX_ENTRIES_PER_DAY = 2


def decide(bars, account, state) -> float:
    close = bars.close[-1]
    day = int(bars.time[-1]) // DAY_MS  # UTC day of the bar that just closed

    if state.get("day") != day:
        state["day"] = day
        state["entries"] = 0

    if account.position > 0:
        # Previous 10 bars, not counting the bar that just closed.
        if close < np.min(bars.low[-EXIT_BARS - 1:-1]):
            return 0.0
        return account.position

    # Previous 20 bars, not counting the bar that just closed.
    if (state["entries"] < MAX_ENTRIES_PER_DAY
            and close > np.max(bars.high[-ENTRY_BARS - 1:-1])):
        state["entries"] += 1
        return 1.0
    return 0.0
