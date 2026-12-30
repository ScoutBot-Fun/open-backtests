import numpy as np

BREAKOUT = 48
ATR_LEN = 14
VOL_AVG = 200
EXIT_AVG = 50


def _update_atr(bars, state):
    """Wilder ATR(14), advanced only over bars not seen yet; keeps the last 200 ATR/close values."""
    if "last_time" not in state:
        h, l, c = bars.high, bars.low, bars.close
        tr = np.maximum(h[1:ATR_LEN + 1], c[:ATR_LEN]) - np.minimum(l[1:ATR_LEN + 1], c[:ATR_LEN])
        state["atr"] = float(np.mean(tr))
        state["ratios"] = [state["atr"] / float(c[ATR_LEN])]
        start = ATR_LEN + 1
    else:
        start = int(np.searchsorted(bars.time, state["last_time"], side="right"))

    atr = state["atr"]
    ratios = state["ratios"]
    for i in range(start, len(bars.close)):
        prev_close = float(bars.close[i - 1])
        tr = max(float(bars.high[i]), prev_close) - min(float(bars.low[i]), prev_close)
        atr = (atr * (ATR_LEN - 1) + tr) / ATR_LEN
        ratios.append(atr / float(bars.close[i]))
    del ratios[:-VOL_AVG]
    state["atr"] = atr
    state["last_time"] = int(bars.time[-1])


def decide(bars, account, state) -> float:
    _update_atr(bars, state)  # every bar, also while in a position
    close = float(bars.close[-1])

    if account.position > 0:
        if close < np.mean(bars.close[-EXIT_AVG:]):
            return 0.0
        return account.position

    ratios = state["ratios"]
    quiet = len(ratios) == VOL_AVG and ratios[-1] < sum(ratios) / VOL_AVG
    if quiet and close > np.max(bars.high[-BREAKOUT - 1:-1]):
        return 1.0
    return 0.0
