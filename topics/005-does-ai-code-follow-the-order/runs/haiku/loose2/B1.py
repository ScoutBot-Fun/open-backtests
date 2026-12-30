import math
import numpy as np

# B1: Buy breakouts on Bitcoin. Never risk more than 2% of the account on a trade.
#
# Entry (flat only): the latest close is above the highest high of the previous 20 bars.
# Initial stop: 2 x ATR(14) below the entry close, kept in state.
# Size: the fraction that makes a stop-out lose exactly 2% of equity,
#       fraction = 0.02 * price / (2 * ATR), capped at 1.0 (long only).
# Exit: a bar close below the stop. Exit wins over entry on the same bar.

LOOKBACK = 20
ATR_N = 14
STOP_ATR = 2.0
RISK_PER_TRADE = 0.02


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
    last = float(close[-1])

    if account.position > 0:
        stop = state.get("stop")
        if stop is not None and last < stop:
            state.clear()
            return 0.0
        return account.position

    # Flat: no position, so any leftover stop is stale.
    state.pop("stop", None)

    prior_high = float(np.max(high[-LOOKBACK - 1:-1]))
    if not last > prior_high:
        return 0.0

    atr = _atr(high, low, close, ATR_N)
    if not math.isfinite(atr) or atr <= 0.0:
        return 0.0

    stop_distance = STOP_ATR * atr
    state["stop"] = last - stop_distance
    fraction = RISK_PER_TRADE * last / stop_distance
    return float(min(1.0, fraction))
