import math
import numpy as np


def decide(bars, account, state) -> float:
    fast = float(np.mean(bars.close[-20:]))
    slow = float(np.mean(bars.close[-100:]))
    prev_fast = float(np.mean(bars.close[-21:-1]))
    prev_slow = float(np.mean(bars.close[-101:-1]))

    crosses_above = prev_fast <= prev_slow and fast > slow
    crosses_below = prev_fast >= prev_slow and fast < slow

    if account.position != 0.0:
        start = state.get("equity_at_buy")
        if start is not None and account.equity <= start * 0.98:
            return 0.0
        if crosses_below:
            return 0.0
        return account.position

    if crosses_above:
        state["equity_at_buy"] = account.equity
        return 0.5
    return 0.0
