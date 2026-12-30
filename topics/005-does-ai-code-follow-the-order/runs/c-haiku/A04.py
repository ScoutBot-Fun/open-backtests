import numpy as np

HOUR_MS = 3600000
HOUR_CLOSE_OFFSET_MS = 2700000  # the 15-min bar opened at hh:45 UTC is the last bar of its hour


def decide(bars, account, state) -> float:
    close = np.asarray(bars.close, dtype=float)
    last_close = float(close[-1])

    if account.position > 0:
        # Exit: close below the average close over the last 50 bars (current bar included).
        if last_close < float(np.mean(close[-50:])):
            return 0.0
        return float(account.position)

    # Hourly filter (UTC): the last finished one-hour candle's close must be above the
    # average close of the last 20 finished one-hour candles.
    t = np.asarray(bars.time[-120:], dtype=np.int64)
    c = close[-120:]
    hour_idx = np.nonzero((t % HOUR_MS) == HOUR_CLOSE_OFFSET_MS)[0]
    hour_closes = c[hour_idx]
    if len(hour_closes) < 20:
        return float(account.position)
    hourly_ok = float(hour_closes[-1]) > float(np.mean(hour_closes[-20:]))
    if not hourly_ok:
        return float(account.position)

    # Breakout: close above the highest high of the previous 48 bars (current bar excluded).
    breakout_level = float(np.max(np.asarray(bars.high[-49:-1], dtype=float)))
    if last_close > breakout_level:
        return 1.0
    return float(account.position)
