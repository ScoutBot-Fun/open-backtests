import math
import numpy as np

DAY_MS = 86_400_000
AVG_BARS = 50
DAILY_LOSS = 0.02


def decide(bars, account, state) -> float:
    close = bars.close[-1]
    equity = account.equity
    day = int(bars.time[-1]) // DAY_MS  # UTC day of the bar that just closed

    if "day" not in state:
        # First call: measure the first day from the account value now.
        state["day"] = day
        state["reference"] = equity
        state["stopped"] = False
    elif state["day"] != day:
        # New day: measure from the account value at the previous day's last close.
        state["day"] = day
        state["reference"] = state["last_equity"]
        state["stopped"] = False
    state["last_equity"] = equity

    if equity <= state["reference"] * (1.0 - DAILY_LOSS):
        state["stopped"] = True
    if state["stopped"]:
        return 0.0

    average = np.mean(bars.close[-AVG_BARS:])
    if close > average:
        return 1.0
    if close < average:
        return 0.0
    return account.position
