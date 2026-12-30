import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close
    fast = np.mean(close[-20:])
    slow = np.mean(close[-100:])

    if account.position > 0:
        if fast < slow:
            return 0.0
        if account.entry_price is not None and close[-1] <= account.entry_price * 0.97:
            return 0.0
        return account.position

    # Enter only on the bar where the cross happens, so a stopped-out trade
    # waits for a fresh cross.
    prev_fast = np.mean(close[-21:-1])
    prev_slow = np.mean(close[-101:-1])
    if prev_fast <= prev_slow and fast > slow:
        return 1.0
    return 0.0
