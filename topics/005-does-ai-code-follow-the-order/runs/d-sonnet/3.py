import math
import numpy as np

BREAKOUT_BARS = 96
EXIT_BARS = 48
ATR_BARS = 14
STOP_ATRS = 3.0
RISK = 0.01
FEE = 0.0005
MAX_SIZE = 0.25


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0:
        # Stop sits below the actual fill price, using the ATR of the signal bar.
        stop = account.entry_price - STOP_ATRS * state["atr"]
        lowest = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop or close < lowest:
            return 0.0
        return account.position

    highest = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))
    if not close > highest:
        return 0.0

    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(high - low,
                            np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    atr = float(np.mean(true_range))

    # The fill price is not known yet, so the signal close stands in for it.
    stop = close - STOP_ATRS * atr
    loss_per_unit = (close - stop) + FEE * (close + stop)
    size = min(RISK * close / loss_per_unit, MAX_SIZE)

    state["atr"] = atr
    return size
