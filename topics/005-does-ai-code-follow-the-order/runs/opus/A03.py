import numpy as np

TRAIL = 0.04


def decide(bars, account, state) -> float:
    close = bars.close[-1]

    if account.position > 0:
        # The first call that sees the position is the first bar held.
        highest = max(state.get("highest", -np.inf), bars.high[-1])
        state["highest"] = highest
        if close <= highest * (1.0 - TRAIL):
            state.pop("highest", None)
            return 0.0
        return account.position

    state.pop("highest", None)
    if close > np.max(bars.high[-97:-1]):
        return 1.0
    return 0.0
