import numpy as np

LOOKBACK = 96
STOP = 0.02
ARM = 0.02
MAX_BARS = 192


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        # held == 1 at the close of the bar whose open filled the entry.
        state["held"] = state.get("held", 0) + 1
        entry = account.entry_price
        if close >= entry * (1 + ARM):
            state["armed"] = True

        stop_hit = close <= entry * (1 - STOP)
        breakeven_hit = state.get("armed", False) and close <= entry
        # Deciding at held == 192 fills at the open exactly 192 bars after the entry fill.
        time_up = state["held"] >= MAX_BARS
        if stop_hit or breakeven_hit or time_up:
            state.clear()
            return 0.0
        return account.position

    state.clear()
    if close > np.max(bars.high[-LOOKBACK - 1:-1]):
        return 1.0
    return 0.0
