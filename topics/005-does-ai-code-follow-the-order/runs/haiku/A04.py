import numpy as np


def decide(bars, account, state):
    # Breakout filtered by the last finished one-hour candle, long only, full size.
    # Entry (flat only): close above the highest high of the previous 48 bars, AND the close of
    #   the last finished UTC one-hour candle is above the average close of the last 20 finished
    #   one-hour candles (the last finished one included).
    # Exit: close below the 50-bar average close (SMA50, bar just closed included).
    close = bars.close
    high = bars.high
    n = len(close)

    if account.position == 0:
        quarter = 900000      # 15 minutes in ms
        hour = 3600000        # 1 hour in ms

        # End time (ms) of the bar that just closed.
        end = int(bars.time[-1]) + quarter
        # End of the last finished UTC hour = start of the hour in progress.
        hour_end = (end // hour) * hour
        # Number of 15-minute bars of the hour in progress that have already closed.
        k = (end - hour_end) // quarter
        # Index of the last 15-minute bar of the last finished hour: its close is the hourly close.
        last_idx = n - 1 - k

        # Closes of the last 20 finished hourly candles, every 4 bars back.
        hour_closes = close[last_idx - 4 * np.arange(20)]

        breakout = close[-1] > np.max(high[-49:-1])
        hour_ok = close[last_idx] > np.mean(hour_closes)

        if breakout and hour_ok:
            return 1.0
        return 0.0

    # Holding: exit when the close is below the 50-bar average close.
    if close[-1] < np.mean(close[-50:]):
        return 0.0
    return account.position
