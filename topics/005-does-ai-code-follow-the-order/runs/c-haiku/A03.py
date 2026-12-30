import numpy as np


def decide(bars, account, state) -> float:
    # Breakout above the highest high of the previous 96 bars, then a 4% trailing stop
    # from the highest high seen since the first bar whose close holds the position.
    high = np.asarray(bars.high, dtype=float)
    last_close = float(bars.close[-1])
    last_high = float(high[-1])

    if account.position > 0:
        if not state.get("held"):
            # First bar at whose close we hold the position: its high starts the count.
            state["held"] = True
            state["peak"] = last_high
        else:
            state["peak"] = max(float(state["peak"]), last_high)

        if last_close <= 0.96 * float(state["peak"]):
            state["held"] = False
            state.pop("peak", None)
            return 0.0
        return float(account.position)

    # Flat: reset trailing state and look for a breakout.
    state["held"] = False
    state.pop("peak", None)
    breakout_level = float(np.max(high[-97:-1]))
    if last_close > breakout_level:
        return 1.0
    return float(account.position)
