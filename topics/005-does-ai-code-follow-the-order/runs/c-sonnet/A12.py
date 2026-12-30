import math
import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close
    fast = np.mean(close[-50:])
    slow = np.mean(close[-200:])
    prev_fast = np.mean(close[-51:-1])
    prev_slow = np.mean(close[-201:-1])

    if prev_fast <= prev_slow and fast > slow:
        return 0.5
    if prev_fast >= prev_slow and fast < slow:
        return -0.5
    return account.position
