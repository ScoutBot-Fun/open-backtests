import math
import numpy as np


def atr14(bars):
    high = bars.high[-14:]
    low = bars.low[-14:]
    prev_close = bars.close[-15:-1]
    tr = np.maximum(high - low,
                    np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return float(np.mean(tr))


def decide(bars, account, state):
    close = float(bars.close[-1])

    if account.position != 0.0:
        # Levels are measured from the closing price at the decision, not the fill.
        if close <= state["ref"] - 2.0 * state["atr"]:
            return 0.0
        if close >= state["ref"] + 4.0 * state["atr"]:
            return 0.0
        return account.position

    highest = float(np.max(bars.high[-97:-1]))
    if close > highest:
        atr = atr14(bars)
        if atr <= 0.0:
            return 0.0
        state["ref"] = close
        state["atr"] = atr
        # size * (2 * ATR / close) = 1% of the account
        return min(1.0, 0.01 * close / (2.0 * atr))
    return 0.0
