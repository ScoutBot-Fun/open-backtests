import numpy as np

ATR_N = 14
AVG_N = 200


def _quiet(bars):
    n_tr = AVG_N + ATR_N - 1
    high = np.asarray(bars.high[-n_tr:], dtype=float)
    low = np.asarray(bars.low[-n_tr:], dtype=float)
    closes = np.asarray(bars.close[-(n_tr + 1):], dtype=float)
    prev = closes[:-1]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev), np.abs(low - prev)))
    atr = np.convolve(tr, np.ones(ATR_N) / ATR_N, mode="valid")  # last 200 bars
    ratio = atr / closes[-AVG_N:]
    return float(ratio[-1]) < float(np.mean(ratio))


def decide(bars, account, state):
    if len(bars.close) < AVG_N + ATR_N:
        return account.position
    close = float(bars.close[-1])

    # Exit rule; it also wins over an entry signal on the same bar.
    if close < float(np.mean(bars.close[-50:])):
        return 0.0
    if account.position != 0.0:
        return account.position

    if close > float(np.max(bars.high[-49:-1])) and _quiet(bars):
        return 1.0
    return 0.0
