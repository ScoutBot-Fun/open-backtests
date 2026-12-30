"""B1: buy breakouts on Bitcoin, never risking more than 2% of the account on a trade."""
import math
import numpy as np

ENTRY_BARS = 192        # breakout level: highest high of the previous 2 days
EXIT_BARS = 96          # trend is over: close below the lowest low of the previous day
ATR_BARS = 14
STOP_ATR = 4.0          # stop distance below the entry price, in ATRs ...
MIN_STOP = 0.015        # ... but never closer than 1.5%
MAX_RISK = 0.02         # most of the account one trade may lose
SLIP_FACTOR = 2.0       # size as if the stop filled at twice its distance (stops act on closes only)
ROUND_TRIP_FEE = 0.001  # 0.05% in, 0.05% out


def _atr(bars):
    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return float(np.mean(tr))


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        stop = account.entry_price * (1.0 - state["stop_frac"])
        channel_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop or close < channel_low:
            return 0.0
        return account.position

    if len(bars.close) < ENTRY_BARS + 1:
        return 0.0

    if close > float(np.max(bars.high[-ENTRY_BARS - 1:-1])):
        stop_frac = max(MIN_STOP, STOP_ATR * _atr(bars) / close)
        size = min(1.0, MAX_RISK / (SLIP_FACTOR * stop_frac + ROUND_TRIP_FEE))
        # The stop is measured from the real fill price, so a gap at entry does not change the risk.
        state["stop_frac"] = stop_frac
        return size
    return 0.0
