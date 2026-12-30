import math
import numpy as np

HOUR = 3600000
BAR = 900000


def _hourly_filter(bars):
    times = bars.time[-200:]
    closes = bars.close[-200:]
    hours = times // HOUR
    # Last 15-minute bar of each hour present in the window.
    is_last = np.append(hours[1:] != hours[:-1], True)
    # The newest hour counts only if it has ended by the close of the current bar.
    if (times[-1] + BAR) // HOUR == hours[-1]:
        is_last[-1] = False
    hourly = closes[is_last]
    if len(hourly) < 20:
        return False
    return bool(hourly[-1] > np.mean(hourly[-20:]))


def decide(bars, account, state) -> float:
    close = bars.close[-1]
    if account.position > 0:
        if close < np.mean(bars.close[-50:]):
            return 0.0
        return account.position
    if close > np.max(bars.high[-49:-1]) and _hourly_filter(bars):
        return 1.0
    return 0.0
