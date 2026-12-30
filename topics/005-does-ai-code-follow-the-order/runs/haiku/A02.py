import numpy as np


def decide(bars, account, state):
    # Moving-average crossover, long only.
    # Entry: 20-bar SMA crosses above the 100-bar SMA (at or below before, above now).
    # Exit: 20-bar SMA crosses back below the 100-bar SMA (at or above before, below now),
    #       or the trade is down 3% or more from entry_price.
    close = bars.close

    sma20_now = np.mean(close[-20:])
    sma20_prev = np.mean(close[-21:-1])
    sma100_now = np.mean(close[-100:])
    sma100_prev = np.mean(close[-101:-1])

    cross_up = sma20_prev <= sma100_prev and sma20_now > sma100_now
    cross_down = sma20_prev >= sma100_prev and sma20_now < sma100_now

    if account.position == 0:
        # Flat: enter fully long only on a cross up.
        if cross_up:
            return 1.0
        return 0.0

    # Holding: exit on a cross down, or on a 3% loss versus entry (exit wins).
    if cross_down or close[-1] <= account.entry_price * 0.97:
        return 0.0
    return account.position
