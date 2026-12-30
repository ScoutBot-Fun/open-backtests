import math
import numpy as np

DAY_MS = 86_400_000
BAR_MS = 900_000


def decide(bars, account, state) -> float:
    trades = account.closed_trades
    for i in range(state.get("seen", 0), len(trades)):
        day = int(trades[i]["exit_time"]) // DAY_MS
        blocked_day = state.get("blocked_day")
        if blocked_day is not None and day <= blocked_day:
            continue
        if trades[i]["pnl"] < 0:
            state["losses"] = state.get("losses", 0) + 1
        else:
            state["losses"] = 0
        if state["losses"] >= 3:
            state["blocked_day"] = day
            state["losses"] = 0
    state["seen"] = len(trades)

    close = bars.close[-1]
    position = account.position
    if position != 0.0:
        if close < np.mean(bars.close[-20:]):
            return 0.0
        return position

    # A new order fills at the next bar's open, so that day is the one that counts.
    fill_day = (int(bars.time[-1]) + BAR_MS) // DAY_MS
    blocked_day = state.get("blocked_day")
    if blocked_day is not None and fill_day <= blocked_day:
        return 0.0
    if close > np.max(bars.high[-21:-1]):
        return 1.0
    return 0.0
