import math
import numpy as np


def _atr_ratio_last_200(bars, count=200, period=14):
    # ATR(14) / close for each of the last `count` bars, oldest first.
    need = count + period + 1
    h = np.asarray(bars.high[-need:], dtype=float)
    lo = np.asarray(bars.low[-need:], dtype=float)
    cl = np.asarray(bars.close[-need:], dtype=float)
    h1 = h[1:]
    l1 = lo[1:]
    prev_close = cl[:-1]
    tr = np.maximum(h1 - l1, np.maximum(np.abs(h1 - prev_close), np.abs(l1 - prev_close)))
    # Plain mean of the last 14 true ranges, for each bar.
    atr = np.convolve(tr, np.ones(period) / period, mode="valid")
    atr = atr[-count:]
    closes = cl[-count:]
    return atr / closes


def decide(bars, account, state):
    c = float(bars.close[-1])

    if account.position == 0.0:
        # Entries only: breakout above the highest high of the previous 48 bars,
        # and only in a quiet market (current ATR/close below its 200-bar average).
        if c > float(np.max(bars.high[-49:-1])):
            ratio = _atr_ratio_last_200(bars)
            if ratio[-1] < float(np.mean(ratio)):
                return 1.0
        return 0.0

    # Holding: exit when price closes below the 50-bar average price.
    ma50 = float(np.mean(bars.close[-50:]))
    if c < ma50:
        return 0.0

    return float(account.position)
