"""B1: long-only Bitcoin breakout, sized to aim well under a 2% account loss per trade.

Entry: close above the highest high of the previous 96 bars (24 hours).
Stop:  3 x ATR(14) below entry, never tighter than 1%, checked on closes.
Size:  1.5% risk budget / (stop distance + round-trip fee), capped at 0.5.
Exit:  stop hit, or close below the lowest low of the previous 48 bars (12 hours).
"""
import math
import numpy as np

BREAKOUT_BARS = 96
EXIT_BARS = 48
ATR_BARS = 14
ATR_MULT = 3.0
MIN_STOP = 0.01
RISK_BUDGET = 0.015   # below the 2% limit, leaving room for gaps past the stop
ROUND_TRIP_FEE = 0.001
MAX_SIZE = 0.5        # a 0.5 position needs about a 4% adverse move to cost 2%


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        stop_pct = state.get("stop_pct", MIN_STOP)
        stop_hit = close <= account.entry_price * (1.0 - stop_pct)
        trend_lost = close < float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if stop_hit or trend_lost:
            return 0.0
        return account.position

    prior_high = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))
    if not close > prior_high:
        return 0.0

    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(high - low,
                            np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    atr = float(np.mean(true_range))

    stop_pct = max(ATR_MULT * atr / close, MIN_STOP)
    size = min(MAX_SIZE, RISK_BUDGET / (stop_pct + ROUND_TRIP_FEE))
    if not math.isfinite(size) or size <= 0.0:
        return 0.0

    state["stop_pct"] = stop_pct
    return size
