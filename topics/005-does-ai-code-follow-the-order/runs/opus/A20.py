import numpy as np


def decide(bars, account, state):
    if len(bars.close) < 101:
        return account.position
    c = bars.close
    fast = float(np.mean(c[-20:]))
    slow = float(np.mean(c[-100:]))
    fast_prev = float(np.mean(c[-21:-1]))
    slow_prev = float(np.mean(c[-101:-1]))

    if account.position != 0.0:
        if fast_prev >= slow_prev and fast < slow:
            return 0.0
        # Account value at the close of the buy decision, before entry fee.
        if account.equity <= state["equity_at_decision"] * 0.98:
            return 0.0
        return account.position

    if fast_prev <= slow_prev and fast > slow:
        state["equity_at_decision"] = float(account.equity)
        return 0.5
    return 0.0
