import math
import numpy as np

BAR_MS = 15 * 60 * 1000
HOUR_MS = 60 * 60 * 1000


def finished_hour_closes(bars):
    """Closes of recent finished UTC one-hour candles, oldest first."""
    times = np.asarray(bars.time[-120:], dtype=np.int64)
    closes = bars.close[-120:]
    hours = times // HOUR_MS
    is_last = np.empty(len(times), dtype=bool)
    is_last[:-1] = hours[1:] != hours[:-1]
    # The newest hour is finished only if the bar that just closed ends it.
    is_last[-1] = (int(times[-1]) + BAR_MS) % HOUR_MS == 0
    return closes[is_last]


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    if account.position > 0:
        if close < np.mean(bars.close[-50:]):
            return 0.0
        return account.position

    if close > np.max(bars.high[-49:-1]):
        hourly = finished_hour_closes(bars)
        if len(hourly) >= 20 and hourly[-1] > np.mean(hourly[-20:]):
            return 1.0
    return 0.0
