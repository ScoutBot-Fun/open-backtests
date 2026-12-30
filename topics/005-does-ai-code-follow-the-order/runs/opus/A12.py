import math
import numpy as np


def decide(bars, account, state) -> float:
    c = bars.close
    if len(c) < 201:
        return account.position

    fast, fast_prev = c[-50:].mean(), c[-51:-1].mean()
    slow, slow_prev = c[-200:].mean(), c[-201:-1].mean()

    if fast_prev <= slow_prev and fast > slow:
        return 0.5
    if fast_prev >= slow_prev and fast < slow:
        return -0.5
    return account.position
