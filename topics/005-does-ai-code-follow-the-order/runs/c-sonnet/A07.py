import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])
    day = int(bars.time[-1]) // 86400000
    equity = float(account.equity)

    if "day" not in state:
        state["day"] = day
        state["day_ref"] = equity
        state["halted"] = False
    elif day != state["day"]:
        state["day"] = day
        state["day_ref"] = state["last_equity"]
        state["halted"] = False
    state["last_equity"] = equity

    if equity <= state["day_ref"] * 0.98:
        state["halted"] = True
    if state["halted"]:
        return 0.0

    average = float(np.mean(bars.close[-50:]))
    if close > average:
        return 1.0
    if close < average:
        return 0.0
    return account.position
