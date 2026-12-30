import numpy as np

# A17: weekday 13:30-20:00 UTC session. Breakout long on 16-bar high, entries only while the
# decision moment is in [13:30, 19:00), exit on 16-bar low, flat before the 20:00 bar opens.

LOOKBACK = 16
SESSION_START_MIN = 13 * 60 + 30   # 810
ENTRY_END_MIN = 19 * 60            # 1140
SESSION_END_MIN = 20 * 60          # 1200
BAR_MS = 15 * 60 * 1000
DAY_MS = 24 * 60 * 60 * 1000


def decide(bars, account, state) -> float:
    close = bars.close
    high = bars.high
    low = bars.low
    cur = len(close) - 1
    last = float(close[-1])

    # Decision moment = close of the bar that just ended (UTC).
    decision_ms = int(bars.time[-1]) + BAR_MS
    weekday = ((decision_ms // DAY_MS) + 3) % 7  # 1970-01-01 was a Thursday; Monday = 0
    minute = (decision_ms % DAY_MS) // 60000
    weekday_ok = weekday < 5
    in_session = weekday_ok and SESSION_START_MIN <= minute < SESSION_END_MIN
    in_entry_window = weekday_ok and SESSION_START_MIN <= minute < ENTRY_END_MIN

    if account.position > 0:
        # Next bar opens at or after 20:00 (or outside the week): must be flat by then.
        if not in_session:
            return 0.0
        if cur >= LOOKBACK and last < float(np.min(low[-(LOOKBACK + 1):-1])):
            return 0.0
        return float(account.position)

    if not in_entry_window or cur < LOOKBACK + 1:
        return 0.0
    if last > float(np.max(high[-(LOOKBACK + 1):-1])):
        return 1.0
    return 0.0
