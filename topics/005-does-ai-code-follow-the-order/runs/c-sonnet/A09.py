import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    # ATR(14), Wilder smoothing: seeded from the history once, then updated bar by bar
    if "atr" not in state:
        high = bars.high[1:]
        low = bars.low[1:]
        prev = bars.close[:-1]
        tr = np.maximum(high - low, np.maximum(np.abs(high - prev), np.abs(low - prev)))
        atr = float(np.mean(tr[:14]))
        for value in tr[14:]:
            atr += (float(value) - atr) / 14.0
    else:
        high = float(bars.high[-1])
        low = float(bars.low[-1])
        prev = float(bars.close[-2])
        tr = max(high - low, abs(high - prev), abs(low - prev))
        atr = state["atr"] + (tr - state["atr"]) / 14.0
    state["atr"] = atr

    if account.position > 0:
        if close <= state["stop"] or close >= state["target"]:
            return 0.0
        return account.position

    if atr > 0 and close > float(np.max(bars.high[-97:-1])):
        state["stop"] = close - 2.0 * atr
        state["target"] = close + 4.0 * atr
        return min(1.0, 0.01 * close / (2.0 * atr))
    return account.position
