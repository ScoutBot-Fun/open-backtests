import math
import numpy as np


def decide(bars, account, state) -> float:
    bar_ms = 15 * 60 * 1000
    day_ms = 24 * 60 * 60 * 1000

    # The decision is made at the close of the bar that just ended.
    moment = int(bars.time[-1]) + bar_ms
    day = moment // day_ms
    minute = (moment % day_ms) // 60000
    weekday = (day + 3) % 7  # Monday = 0 (1970-01-01 was a Thursday)

    session_start = 13 * 60 + 30
    entry_end = 19 * 60
    session_end = 20 * 60

    if weekday >= 5 or minute < session_start or minute >= session_end:
        return 0.0

    close = float(bars.close[-1])
    low_break = close < float(np.min(bars.low[-17:-1]))

    if account.position != 0.0:
        if low_break:
            return 0.0
        return account.position

    if low_break:
        return 0.0
    if minute < entry_end and close > float(np.max(bars.high[-17:-1])):
        return 1.0
    return 0.0
