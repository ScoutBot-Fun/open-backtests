import math
import numpy as np

DAY_MS = 86400000


def decide(bars, account, state):
    close = float(bars.close[-1])
    day = int(bars.time[-1]) // DAY_MS
    equity = float(account.equity)

    if "day" not in state:
        # First call: the reference is the account value right now.
        state["day"] = day
        state["reference"] = equity
        state["halted"] = False
    elif state["day"] != day:
        # New day: the reference is the equity at the previous day's last close.
        state["day"] = day
        state["reference"] = state["last_equity"]
        state["halted"] = False
    state["last_equity"] = equity

    if equity <= state["reference"] * 0.98:
        state["halted"] = True
    if state["halted"]:
        return 0.0

    sma = float(np.mean(bars.close[-50:]))
    if account.position != 0.0:
        if close < sma:
            return 0.0
        return account.position

    if close > sma:
        return 1.0
    return 0.0
