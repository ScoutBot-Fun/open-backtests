import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0.0:
        # Stop and target are fixed from the deciding close and its ATR
        if close <= state["stop"] or close >= state["target"]:
            return 0.0
        return account.position

    if close > float(np.max(bars.high[-97:-1])):
        high = bars.high[-14:]
        low = bars.low[-14:]
        prev_close = bars.close[-15:-1]
        true_range = np.maximum(
            high - low,
            np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
        )
        atr = float(np.mean(true_range))

        state["stop"] = close - 2.0 * atr
        state["target"] = close + 4.0 * atr

        # A drop of 2 ATR from this close costs 1% of the account, capped at the full account
        if atr <= 0.0:
            return 1.0
        return min(1.0, 0.01 * close / (2.0 * atr))
    return 0.0
