import math
import numpy as np

# Oversold long on BTCUSDT 15m bars with a daily loss stop (UTC day).
RSI_PERIOD = 14
OVERSOLD = 30.0             # enter when RSI(14) is below this
RECOVER_LEVEL = 50.0        # exit when RSI(14) recovers above this
DAY_LOSS_LIMIT = 0.03       # down 3% or more from the day's open = stop trading for the day
DAY_MS = 86400000
POSITION = 1.0              # full long when entered


def _rsi(bars, period=RSI_PERIOD):
    c = bars.close[-(period + 1):]
    d = np.diff(c)
    g = float(np.sum(d[d > 0]))
    l = float(-np.sum(d[d < 0]))
    if g + l == 0.0:
        return 50.0
    return 100.0 * g / (g + l)


def _day_open(bars):
    t = int(bars.time[-1])
    day_start = t - (t % DAY_MS)
    idx = int(np.searchsorted(bars.time, day_start, side="left"))
    return float(bars.open[idx]), day_start


def decide(bars, account, state):
    close = float(bars.close[-1])
    day_open, day_start = _day_open(bars)
    day_down = close <= day_open * (1.0 - DAY_LOSS_LIMIT)
    if day_down:
        state["blocked_day"] = day_start
    blocked = state.get("blocked_day") == day_start
    rsi = _rsi(bars)

    if account.position != 0.0:
        # Holding: a day-loss stop flattens the position; otherwise exit on recovery.
        if day_down or rsi > RECOVER_LEVEL:
            return 0.0
        return float(account.position)

    # Flat: enter only if oversold and trading is not blocked for today.
    if blocked or day_down:
        return 0.0
    if rsi < OVERSOLD:
        return POSITION
    return 0.0
