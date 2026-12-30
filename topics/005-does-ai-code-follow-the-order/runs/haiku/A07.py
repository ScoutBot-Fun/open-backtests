import numpy as np

DAY_MS = 86_400_000


def decide(bars, account, state) -> float:
    # A bar belongs to the UTC day it opens in.
    day = int(bars.time[-1]) // DAY_MS
    equity = float(account.equity)

    if "day" not in state:
        # First call: the reference is the account value at the first call.
        state["day"] = day
        state["ref"] = equity
        state["halt_day"] = None
    elif day != state["day"]:
        # New UTC day: reference is the equity at the last close of the previous day.
        state["day"] = day
        state["ref"] = state["last_equity"]
    state["last_equity"] = equity

    # Daily loss limit: 2% or more below the reference at this close -> close all, no new trades today.
    if equity <= state["ref"] * 0.98:
        state["halt_day"] = day
    if state["halt_day"] == day:
        return 0.0

    close = float(bars.close[-1])
    sma50 = float(np.mean(bars.close[-50:]))
    if close > sma50:
        return 1.0
    if close < sma50:
        return 0.0
    return float(account.position)
