import math
import numpy as np

ENTRY_BARS = 96
ATR_BARS = 14
RISK = 0.01
STOP_ATR = 2.0
TARGET_ATR = 4.0


def _update_atr(bars, state):
    """Wilder's ATR(14): full pass on the first call, one step per bar afterwards."""
    if "atr" not in state:
        high = bars.high[1:]
        low = bars.low[1:]
        prev_close = bars.close[:-1]
        tr = np.maximum(high - low,
                        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
        atr = float(np.mean(tr[:ATR_BARS]))
        for value in tr[ATR_BARS:]:
            atr = (atr * (ATR_BARS - 1) + float(value)) / ATR_BARS
    else:
        high = float(bars.high[-1])
        low = float(bars.low[-1])
        prev_close = float(bars.close[-2])
        tr = max(high - low, abs(high - prev_close), abs(low - prev_close))
        atr = (state["atr"] * (ATR_BARS - 1) + tr) / ATR_BARS
    state["atr"] = atr
    return atr


def decide(bars, account, state) -> float:
    atr = _update_atr(bars, state)  # every call, so that no bar is missed
    close = float(bars.close[-1])

    if account.position > 0:
        if close <= state["stop"] or close >= state["target"]:
            return 0.0
        return account.position

    # Previous 96 bars, not counting the bar that just closed.
    if close > np.max(bars.high[-ENTRY_BARS - 1:-1]):
        # size * (2 * ATR / close) = 1% of the account
        risk_fraction = STOP_ATR * atr / close
        size = min(1.0, RISK / risk_fraction) if risk_fraction > 0 else 1.0
        state["stop"] = close - STOP_ATR * atr
        state["target"] = close + TARGET_ATR * atr
        return size
    return 0.0
