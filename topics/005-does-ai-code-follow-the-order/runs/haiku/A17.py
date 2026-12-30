import math
import numpy as np

MS_PER_DAY = 86400000
BAR_MS = 15 * 60 * 1000


def decide(bars, account, state):
    # The decision moment is the close of the bar that just closed: bar open + 15 minutes.
    moment = int(bars.time[-1]) + BAR_MS
    weekday = (moment // MS_PER_DAY + 3) % 7   # 0 = Monday (1970-01-01 was a Thursday)
    minute = (moment % MS_PER_DAY) // 60000    # minutes since 00:00 UTC

    # Trading window: Monday to Friday, decision moments from 13:30 up to 20:00 (exclusive).
    # Outside it we must be flat; at 20:00 the position is gone.
    in_days = weekday < 5
    if not (in_days and 810 <= minute < 1200):
        return 0.0

    c = float(bars.close[-1])

    if account.position == 0.0:
        # Entries: decision moment from 13:30 up to but not including 19:00 (1140 minutes).
        if minute < 1140 and c > float(np.max(bars.high[-17:-1])):
            return 1.0
        return 0.0

    # Holding: exit when price closes below the lowest low of the previous 16 bars.
    if c < float(np.min(bars.low[-17:-1])):
        return 0.0

    return float(account.position)
