import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close

    fast = float(np.mean(close[-50:]))
    slow = float(np.mean(close[-200:]))
    prev_fast = float(np.mean(close[-51:-1]))
    prev_slow = float(np.mean(close[-201:-1]))

    if prev_fast <= prev_slow and fast > slow:
        return 0.5
    if prev_fast >= prev_slow and fast < slow:
        return -0.5

    # No cross on this bar: keep what we hold (flat until the first cross)
    return account.position
