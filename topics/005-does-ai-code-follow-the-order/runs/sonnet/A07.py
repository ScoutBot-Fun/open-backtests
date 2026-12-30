import math
import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    day = int(bars.time[-1]) // 86_400_000
    equity = float(account.equity)

    if "day" not in state:
        # First day: measure from the account value at the first call
        state["day"] = day
        state["base"] = equity
        state["halted"] = False
    elif state["day"] != day:
        # New day: measure from the account value at the previous day's last close
        state["day"] = day
        state["base"] = state["last_equity"]
        state["halted"] = False
    state["last_equity"] = equity

    # Daily loss limit: 2% or more below the baseline closes everything for the day
    if equity <= state["base"] * 0.98:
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
