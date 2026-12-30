import numpy as np

LOOKBACK = 48
MAX_DROP = 0.10
PAUSE = 672


def decide(bars, account, state):
    state["n"] = state.get("n", -1) + 1
    n = state["n"]
    equity = account.equity

    resume = state.get("resume")
    if resume is not None:
        if n < resume:
            return 0.0
        # The 672nd bar after the brake: trade again, with a fresh high.
        state["resume"] = None
        state["peak"] = equity

    state["peak"] = max(state.get("peak", equity), equity)
    if equity <= state["peak"] * (1 - MAX_DROP):
        state["resume"] = n + PAUSE
        return 0.0

    if len(bars.close) < LOOKBACK + 1:
        return account.position

    price = bars.close[-1]
    if account.position > 0:
        if price < np.min(bars.low[-LOOKBACK - 1:-1]):
            return 0.0
        return account.position
    if price > np.max(bars.high[-LOOKBACK - 1:-1]):
        return 1.0
    return 0.0
