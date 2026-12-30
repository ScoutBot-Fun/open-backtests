import math
import numpy as np

BREAKOUT_BARS = 96
EXIT_BARS = 48
ATR_BARS = 14
STOP_ATR = 3.0
RISK = 0.01
MAX_SIZE = 0.25
FEE = 0.0005


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position != 0:
        # Stop is measured from the real fill price, using the signal bar's ATR.
        stop = account.entry_price - STOP_ATR * state["atr"]
        exit_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop or close < exit_low:
            return 0.0
        return account.position

    breakout_high = float(np.max(bars.high[-BREAKOUT_BARS - 1:-1]))
    if close <= breakout_high:
        return 0.0

    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(high - low,
                            np.maximum(np.abs(high - prev_close),
                                       np.abs(low - prev_close)))
    atr = float(np.mean(true_range))

    # The fill price is not known yet, so the signal close stands in for it.
    stop = close - STOP_ATR * atr
    loss_per_unit = (close - stop) + FEE * (close + stop)
    if not math.isfinite(loss_per_unit) or loss_per_unit <= 0:
        return 0.0

    state["atr"] = atr
    return min(RISK * close / loss_per_unit, MAX_SIZE)
