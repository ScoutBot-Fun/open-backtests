import math
import numpy as np

# Long-only trend follower on BTCUSDT 15m bars: enter on a cross above SMA(100),
# exit on a trailing stop, with a cooldown so it does not overtrade.
SMA_PERIOD = 100
ATR_PERIOD = 14
TRAIL_ATR_MULT = 3.0        # exit when close <= highest close since entry minus 3 x ATR(14)
COOLDOWN_BARS = 96          # after an exit, wait 96 bars (one day) before re-entering
POSITION = 1.0              # full long when entered


def _atr(bars, period=ATR_PERIOD):
    h = bars.high[-(period + 1):]
    l = bars.low[-(period + 1):]
    c = bars.close[-(period + 1):]
    prev_c = c[:-1]
    h1 = h[1:]
    l1 = l[1:]
    tr = np.maximum(h1 - l1, np.maximum(np.abs(h1 - prev_c), np.abs(l1 - prev_c)))
    return float(np.mean(tr))


def decide(bars, account, state):
    n = len(bars.close)
    close = float(bars.close[-1])

    if account.position != 0.0:
        # Holding: track the highest close since entry and apply the trailing stop.
        peak = max(float(state.get("peak", close)), close)
        state["peak"] = peak
        stop = peak - TRAIL_ATR_MULT * _atr(bars)
        if close <= stop:
            state.pop("peak", None)
            state["last_exit"] = n
            return 0.0
        return float(account.position)

    # Flat: look for a fresh cross above SMA(100), outside the cooldown.
    state.pop("peak", None)
    if n - int(state.get("last_exit", -10**9)) < COOLDOWN_BARS:
        return 0.0
    prev_close = float(bars.close[-2])
    sma_now = float(np.mean(bars.close[-SMA_PERIOD:]))
    sma_prev = float(np.mean(bars.close[-SMA_PERIOD - 1:-1]))
    if prev_close <= sma_prev and close > sma_now:
        state["peak"] = close
        return POSITION
    return 0.0
