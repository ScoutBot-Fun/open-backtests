import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    sma50 = float(np.mean(bars.close[-50:]))
    below_average = close < sma50

    if account.position != 0.0:
        if below_average:
            return 0.0
        return account.position

    if below_average:
        return 0.0

    if not close > float(np.max(bars.high[-49:-1])):
        return 0.0

    # ATR(14) / close for each of the last 200 bars (needs 14 + 199 true ranges).
    high = np.asarray(bars.high[-213:], dtype=float)
    low = np.asarray(bars.low[-213:], dtype=float)
    closes = np.asarray(bars.close[-214:], dtype=float)
    prev_close = closes[:-1]
    true_range = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    windows = np.lib.stride_tricks.sliding_window_view(true_range, 14)
    atr = windows.mean(axis=1)
    ratio = atr / closes[-200:]

    if ratio[-1] < np.mean(ratio):
        return 1.0
    return 0.0
