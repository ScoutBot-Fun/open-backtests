import numpy as np

BAR_MS = 15 * 60 * 1000
HOUR_MS = 60 * 60 * 1000


def _hourly_filter(bars):
    """Last finished UTC hour closed above the mean of the last 20 finished hours."""
    times = np.asarray(bars.time[-400:], dtype=np.int64)
    closes = bars.close[-400:]
    hours = times // HOUR_MS

    # Index of the last bar of every hour; the newest hour may be unfinished.
    last_idx = np.append(np.flatnonzero(np.diff(hours)), len(hours) - 1)
    if times[-1] + BAR_MS < (hours[-1] + 1) * HOUR_MS:
        last_idx = last_idx[:-1]

    hourly = closes[last_idx[-20:]]
    if len(hourly) < 20:
        return False
    return hourly[-1] > np.mean(hourly)


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    # Exit: close below the 50-bar average. It also overrides an entry.
    if close < np.mean(bars.close[-50:]):
        return 0.0
    if account.position > 0:
        return account.position

    if close > np.max(bars.high[-49:-1]) and _hourly_filter(bars):
        return 1.0
    return 0.0
