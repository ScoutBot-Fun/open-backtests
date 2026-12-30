import math
import numpy as np


def decide(bars, account, state) -> float:
    c = bars.close
    fast = np.mean(c[-20:])
    slow = np.mean(c[-100:])
    prev_fast = np.mean(c[-21:-1])
    prev_slow = np.mean(c[-101:-1])

    if account.position == 0.0:
        if prev_fast <= prev_slow and fast > slow:
            state["equity_at_buy"] = account.equity
            return 0.5
        return 0.0

    # Loss limit, measured against the account at the buy decision.
    if account.equity <= state["equity_at_buy"] * 0.98:
        return 0.0

    if prev_fast >= prev_slow and fast < slow:
        return 0.0

    return account.position
