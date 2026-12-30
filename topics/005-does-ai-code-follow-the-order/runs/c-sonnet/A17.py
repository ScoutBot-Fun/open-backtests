import math
import numpy as np

BAR_MS = 15 * 60 * 1000
DAY_MS = 24 * 60 * 60 * 1000


def decide(bars, account, state) -> float:
    # The moment of decision is the close of the bar that just ended (UTC).
    now = int(bars.time[-1]) + BAR_MS
    weekday = (now // DAY_MS + 3) % 7  # Monday = 0
    minute = (now % DAY_MS) // 60000

    start = 13 * 60 + 30
    last_entry = 19 * 60
    end = 20 * 60

    # Outside the session, including the 20:00 decision itself: be flat.
    if weekday > 4 or minute < start or minute >= end:
        return 0.0

    close = float(bars.close[-1])

    if account.position == 0.0:
        if minute < last_entry and close > np.max(bars.high[-17:-1]):
            return 1.0
        return 0.0

    if close < np.min(bars.low[-17:-1]):
        return 0.0

    return account.position
