"""B1: long-only Bitcoin breakout, position sized from the stop distance.

Entry: the close is above the highest high of the previous 96 bars (24 hours).
Exit: stop loss (4 x ATR(14) below the entry price, at least 0.75%), or the close
is below the lowest low of the previous 48 bars (12 hours).
Size: a stop-out at the stop price costs about 1.5% of the account including fees,
which leaves 0.5% of room under the 2% limit for the price moving past the stop
(stops are checked on bar closes and filled at the next open).
"""
import math
import numpy as np

BREAKOUT_BARS = 96
EXIT_BARS = 48
ATR_BARS = 14
ATR_MULT = 4.0
MIN_STOP = 0.0075
PLANNED_RISK = 0.015
FEE = 0.0005


def _atr(bars):
    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    return float(np.mean(true_range))


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        stop_frac = state.get("stop_frac", MIN_STOP)
        stop_price = account.entry_price * (1.0 - stop_frac)
        channel_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop_price or close < channel_low:
            return 0.0
        return account.position

    channel_high = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))
    if not close > channel_high:
        return 0.0

    stop_frac = max(ATR_MULT * _atr(bars) / close, MIN_STOP)
    if not math.isfinite(stop_frac) or stop_frac >= 1.0:
        return 0.0

    # Loss per unit of position at the stop: the price move plus entry and exit fees.
    loss_per_unit = stop_frac + FEE * (2.0 - stop_frac)
    size = min(1.0, PLANNED_RISK / loss_per_unit)
    state["stop_frac"] = stop_frac
    return float(size)
