import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    # In a trade: only look for an exit, never resize or re-enter on this bar.
    if account.position != 0:
        stop = account.entry_price - 3.0 * state["atr"]
        lowest_low = float(np.min(bars.low[-49:-1]))
        if close <= stop or close < lowest_low:
            return 0.0
        return account.position

    # Flat: breakout of the highest high of the 96 bars before this one.
    if not close > float(np.max(bars.high[-97:-1])):
        return 0.0

    high = bars.high[-14:]
    low = bars.low[-14:]
    prev_close = bars.close[-15:-1]
    true_range = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = float(np.mean(true_range))
    if not math.isfinite(atr) or atr <= 0:
        return 0.0

    # The fill price is not known yet, so size from the signal bar's close.
    fee = 0.0005
    stop = close - 3.0 * atr
    loss_per_unit = (close - stop) + fee * (close + stop)
    size = min(0.01 * close / loss_per_unit, 0.25)

    state["atr"] = atr
    return float(size)
