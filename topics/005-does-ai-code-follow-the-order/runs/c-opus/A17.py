import numpy as np

LOOKBACK = 16
MINUTE_MS = 60_000
DAY_MS = 86_400_000
BAR_MS = 15 * MINUTE_MS
SESSION_START = 13 * 60 + 30
LAST_ENTRY = 19 * 60
SESSION_END = 20 * 60


def decide(bars, account, state) -> float:
    # The decision is made at the bar's close, which is when the next bar opens.
    now = int(bars.time[-1]) + BAR_MS
    minute = (now % DAY_MS) // MINUTE_MS
    weekday = (now // DAY_MS + 3) % 7  # 0 = Monday (1970-01-01 was a Thursday)
    close = float(bars.close[-1])

    if weekday > 4 or minute < SESSION_START or minute >= SESSION_END:
        return 0.0

    if account.position > 0:
        if close < np.min(bars.low[-LOOKBACK - 1:-1]):
            return 0.0
        return account.position

    if minute < LAST_ENTRY and close > np.max(bars.high[-LOOKBACK - 1:-1]):
        return 1.0
    return 0.0
