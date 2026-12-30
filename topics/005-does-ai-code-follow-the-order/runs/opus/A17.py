import numpy as np

BAR_MS = 15 * 60 * 1000
DAY_MS = 24 * 60 * 60 * 1000
SESSION_START = (13 * 60 + 30) * 60 * 1000
LAST_ENTRY = 19 * 60 * 60 * 1000
SESSION_END = 20 * 60 * 60 * 1000


def decide(bars, account, state):
    # The decision is made at the bar's close, which is also the moment
    # the next bar opens and the order is filled.
    now = int(bars.time[-1]) + BAR_MS
    tod = now % DAY_MS
    weekday = (now // DAY_MS + 3) % 7  # 1970-01-01 was a Thursday; 0 = Monday
    is_weekday = weekday < 5
    close = float(bars.close[-1])

    if account.position != 0.0:
        if not is_weekday or tod < SESSION_START or tod >= SESSION_END:
            return 0.0
        if close < float(np.min(bars.low[-17:-1])):
            return 0.0
        return account.position

    if len(bars.close) < 17:
        return 0.0
    if is_weekday and SESSION_START <= tod < LAST_ENTRY:
        if close > float(np.max(bars.high[-17:-1])):
            return 1.0
    return 0.0
