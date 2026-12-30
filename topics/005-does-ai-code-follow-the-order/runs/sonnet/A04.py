import math
import numpy as np

HOUR_MS = 3600000
LAST_QUARTER_MS = 2700000


def hourly_filter(bars) -> bool:
    times = bars.time[-400:]
    closes = bars.close[-400:]
    hours = times // HOUR_MS
    # last bar of each earlier hour
    ends = np.nonzero(hours[1:] != hours[:-1])[0]
    hourly = closes[ends]
    # the current hour is finished only if its :45 bar has just closed
    if times[-1] % HOUR_MS >= LAST_QUARTER_MS:
        hourly = np.append(hourly, closes[-1])
    if len(hourly) < 20:
        return False
    return bool(hourly[-1] > np.mean(hourly[-20:]))


def decide(bars, account, state) -> float:
    close = bars.close[-1]
    if account.position != 0:
        if close < np.mean(bars.close[-50:]):
            return 0.0
        return account.position
    if close > np.max(bars.high[-49:-1]) and hourly_filter(bars):
        return 1.0
    return 0.0
