import math
import numpy as np

# B3: Follow the trend on Bitcoin, long only. Use a trailing stop and don't overtrade.
#
# Trend: SMA(20) crosses above SMA(100) (strictly above now, at or below on the prior bar).
# Entry: full long on that cross, only when flat and after a cooldown of 96 bars (1 day at 15m)
#   since the last exit.
# Trailing stop: the peak close since entry minus 3 x ATR(14). A close below it exits to flat.
# No short side. No other exits, so there is no whipsaw from trend reversals inside the stop.

FAST_N = 20
SLOW_N = 100
ATR_N = 14
TRAIL_ATR = 3.0
COOLDOWN_BARS = 96


def _sma(x, n):
    return float(np.mean(x[-n:]))


def _atr(high, low, close, n):
    h = high[1:]
    l = low[1:]
    prev_close = close[:-1]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_close), np.abs(l - prev_close)))
    return float(np.mean(tr[-n:]))


def decide(bars, account, state):
    close = bars.close
    high = bars.high
    low = bars.low
    n = len(close)
    last = float(close[-1])

    if account.position > 0:
        peak = max(float(state.get("peak", last)), last)
        state["peak"] = peak
        atr = _atr(high, low, close, ATR_N)
        if math.isfinite(atr) and last < peak - TRAIL_ATR * atr:
            state.pop("peak", None)
            state["exit_bar"] = n
            return 0.0
        return account.position

    state.pop("peak", None)

    if n - int(state.get("exit_bar", -10**9)) < COOLDOWN_BARS:
        return 0.0

    fast = _sma(close, FAST_N)
    slow = _sma(close, SLOW_N)
    prev_fast = _sma(close[:-1], FAST_N)
    prev_slow = _sma(close[:-1], SLOW_N)

    if prev_fast <= prev_slow and fast > slow:
        state["peak"] = last
        return 1.0

    return 0.0
