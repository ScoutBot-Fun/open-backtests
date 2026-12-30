import math
import numpy as np

# B1: breakout long on BTCUSDT 15m bars.
# Entry: close above the highest high of the previous 20 bars (strict).
# Sizing: initial stop = entry - 2 * ATR(14); position = 2% of account / stop distance (as a fraction
#         of price), capped at 1.0, so a stop-out loses at most 2% of the account.
# Exit: close at or below the stop (checked on bar closes only). Exit wins over entry.

BREAKOUT_BARS = 20
ATR_PERIOD = 14
STOP_ATR_MULT = 2.0
RISK_FRACTION = 0.02


def _atr(bars, period):
    # Plain mean of the last `period` true ranges.
    high = bars.high[-(period + 1):]
    low = bars.low[-(period + 1):]
    close = bars.close[-(period + 1):]
    prev_close = close[:-1]
    h = high[1:]
    l = low[1:]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_close), np.abs(l - prev_close)))
    return float(np.mean(tr))


def decide(bars, account, state):
    last_close = float(bars.close[-1])

    if account.position != 0.0:
        # Holding: the stop was stored at entry. Fall back to a fresh stop if state is missing.
        stop = state.get("stop")
        if stop is None:
            entry = account.entry_price if account.entry_price is not None else last_close
            stop = entry - STOP_ATR_MULT * _atr(bars, ATR_PERIOD)
            state["stop"] = stop
        if last_close <= stop:
            state.clear()
            return 0.0
        return float(account.position)

    # Flat: nothing to carry over; look for a breakout.
    state.clear()
    prior_high = float(np.max(bars.high[-(BREAKOUT_BARS + 1):-1]))
    if not last_close > prior_high:
        return 0.0

    atr = _atr(bars, ATR_PERIOD)
    stop_distance = STOP_ATR_MULT * atr
    if stop_distance <= 0.0 or last_close <= 0.0:
        return 0.0
    stop_fraction = stop_distance / last_close
    size = min(1.0, RISK_FRACTION / stop_fraction)
    state["stop"] = last_close - stop_distance
    return float(size)
