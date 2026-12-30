"""B1: long-only Bitcoin breakout, position sized to a 2% risk limit.

Entry: close above the highest high of the previous 96 bars (24 hours).
Exits: stop loss, account-loss backstop, or close below the lowest low of the previous 48 bars.
The stop is sized to lose about 1.5%, leaving a 0.5% buffer under the 2% limit, because
stops are checked on bar closes and filled at the next open (gaps can still exceed it).
"""
import math

import numpy as np

ENTRY_BARS = 96
EXIT_BARS = 48
ATR_BARS = 14
ATR_MULT = 3.0
MIN_STOP = 0.01          # stop is never tighter than 1% of price
PLANNED_RISK = 0.015     # planned loss per trade, fraction of the account
ROUND_TRIP_FEE = 0.001   # 0.05% in and 0.05% out


def _atr(bars):
    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(high - low,
                            np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return float(np.mean(true_range))


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        stop_price = account.entry_price * (1.0 - state["stop_pct"])
        stopped = close <= stop_price
        backstop = account.equity <= state["equity_before"] * (1.0 - PLANNED_RISK)
        channel_exit = close < float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if stopped or backstop or channel_exit:
            return 0.0
        return account.position

    if close <= float(np.max(bars.high[-ENTRY_BARS - 1:-1])):
        return 0.0

    stop_pct = max(ATR_MULT * _atr(bars) / close, MIN_STOP)
    size = min(1.0, PLANNED_RISK / (stop_pct + ROUND_TRIP_FEE))
    if not math.isfinite(size) or size <= 0.0:
        return 0.0
    state["stop_pct"] = stop_pct
    state["equity_before"] = account.equity
    return size
