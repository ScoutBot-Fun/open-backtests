import math
import numpy as np

ATR_LEN = 14
AVG_LEN = 200
WARMUP = 400


def _atr_ratios(bars):
    """ATR(14) / close (Wilder smoothing) for the last AVG_LEN bars."""
    size = AVG_LEN + WARMUP + ATR_LEN + 1
    high = bars.high[-size:]
    low = bars.low[-size:]
    close = bars.close[-size:]
    prev = close[:-1]
    tr = np.maximum(
        high[1:] - low[1:],
        np.maximum(np.abs(high[1:] - prev), np.abs(low[1:] - prev)),
    ).tolist()
    closes = close[1:].tolist()

    atr = sum(tr[:ATR_LEN]) / ATR_LEN
    ratios = [atr / closes[ATR_LEN - 1]]
    for i in range(ATR_LEN, len(tr)):
        atr = (atr * (ATR_LEN - 1) + tr[i]) / ATR_LEN
        ratios.append(atr / closes[i])
    return ratios[-AVG_LEN:]


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position == 0.0:
        if close > np.max(bars.high[-49:-1]):
            ratios = _atr_ratios(bars)
            if ratios[-1] < sum(ratios) / len(ratios):
                return 1.0
        return 0.0

    if close < np.mean(bars.close[-50:]):
        return 0.0

    return account.position
