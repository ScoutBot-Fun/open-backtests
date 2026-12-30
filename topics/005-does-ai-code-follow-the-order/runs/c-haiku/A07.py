import math
import numpy as np

MA_BARS = 50                 # 50-bar average of closing prices, including the bar just closed
DAILY_LOSS_LIMIT = 0.02      # 2% below the previous day's last close equity
MS_PER_DAY = 86400000        # UTC day boundary


def decide(bars, account, state) -> float:
    day = int(bars.time[-1]) // MS_PER_DAY
    equity = float(account.equity)

    if "day" not in state:
        # first call: reference is the account value at the first call
        state["day"] = day
        state["ref"] = equity
    elif day != state["day"]:
        # new day: reference is the equity at the last close of the previous day
        state["day"] = day
        state["ref"] = state["last_equity"]
    state["last_equity"] = equity

    if state.get("halt_day") == day:
        return 0.0

    if equity <= state["ref"] * (1.0 - DAILY_LOSS_LIMIT):
        state["halt_day"] = day
        return 0.0

    ma = float(np.mean(bars.close[-MA_BARS:]))
    close = float(bars.close[-1])
    if close > ma:
        return 1.0
    if close < ma:
        return 0.0
    return float(account.position)
