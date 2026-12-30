import math
import numpy as np

ENTRY_LOOKBACK = 96          # highest high of the previous 96 bars (excludes the current bar)
ATR_PERIOD = 14
RISK_FRACTION = 0.01         # a 2-ATR adverse move costs 1% of the account
STOP_ATRS = 2.0
TARGET_ATRS = 4.0


def _atr(bars, period):
    # simple average of true range over the last `period` bars, including the bar just closed
    h = bars.high[-period:]
    lo = bars.low[-period:]
    prev_close = bars.close[-period - 1:-1]
    tr = np.maximum(h - lo, np.maximum(np.abs(h - prev_close), np.abs(lo - prev_close)))
    return float(np.mean(tr))


def decide(bars, account, state) -> float:
    n = len(bars.close)
    close = float(bars.close[-1])
    in_position = abs(account.position) > 1e-12

    if in_position:
        if "entry_close" not in state:
            return float(account.position)
        entry_close = state["entry_close"]
        entry_atr = state["entry_atr"]
        if close <= entry_close - STOP_ATRS * entry_atr or close >= entry_close + TARGET_ATRS * entry_atr:
            state.clear()
            return 0.0
        # keep the size decided at entry for the whole trade
        return float(state["size"])

    if n < ENTRY_LOOKBACK + 1:
        return 0.0
    highest_high = float(np.max(bars.high[-(ENTRY_LOOKBACK + 1):-1]))
    if close <= highest_high:
        return 0.0

    atr = _atr(bars, ATR_PERIOD)
    if atr <= 0.0:
        # no volatility measure, so no size can be set; stay flat
        return 0.0
    # size so that a 2-ATR drop from this close costs RISK_FRACTION of the account
    size = RISK_FRACTION * close / (STOP_ATRS * atr)
    size = min(1.0, max(0.0, size))
    if size <= 0.0:
        return 0.0
    state["entry_close"] = close
    state["entry_atr"] = atr
    state["size"] = size
    return float(size)
