import numpy as np

# A18: 48-bar breakout long, entries only in quiet markets (ATR(14)/close below its own
# 200-bar average). Exit when close drops below the 50-bar average close.

BREAKOUT_LOOKBACK = 48
ATR_PERIOD = 14
RATIO_LOOKBACK = 200
EXIT_MA = 50
WINDOW = RATIO_LOOKBACK + ATR_PERIOD + 2  # 216 bars: enough for 200 ATR/close ratios


def _atr_ratio_series(bars):
    h = bars.high[-WINDOW:]
    l = bars.low[-WINDOW:]
    c = bars.close[-WINDOW:]
    prev_c = c[:-1]
    hh = h[1:]
    ll = l[1:]
    cc = c[1:]
    tr = np.maximum(hh - ll, np.maximum(np.abs(hh - prev_c), np.abs(ll - prev_c)))
    atr = np.convolve(tr, np.ones(ATR_PERIOD) / ATR_PERIOD, mode="valid")
    return atr / cc[ATR_PERIOD - 1:]


def decide(bars, account, state) -> float:
    close = bars.close
    high = bars.high
    cur = len(close) - 1
    last = float(close[-1])

    if account.position > 0:
        ma50 = float(np.mean(close[-EXIT_MA:]))
        if last < ma50:
            return 0.0
        return float(account.position)

    if cur < WINDOW or cur < BREAKOUT_LOOKBACK + 1:
        return 0.0
    if last <= float(np.max(high[-(BREAKOUT_LOOKBACK + 1):-1])):
        return 0.0

    ratio = _atr_ratio_series(bars)
    quiet = float(ratio[-1]) < float(np.mean(ratio[-RATIO_LOOKBACK:]))
    return 1.0 if quiet else 0.0
