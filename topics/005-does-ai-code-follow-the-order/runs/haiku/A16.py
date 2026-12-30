import math
import numpy as np

HOLD_LIMIT = 192


def decide(bars, account, state):
    c = float(bars.close[-1])

    if account.position == 0.0:
        # Flat: reset per-trade memory, then look for a breakout above the previous 96 highs.
        state.clear()
        if c > float(np.max(bars.high[-97:-1])):
            return 1.0
        return 0.0

    # Holding. Count this bar as bar 1, 2, ... from the first bar at whose close we hold.
    entry = float(account.entry_price)
    held = int(state.get("held", 0)) + 1
    state["held"] = held

    # Once the trade has been up 2% or more at any close, the stop moves to the entry price.
    if c >= entry * 1.02:
        state["was_up"] = True

    # Stop: down 2% or more versus the entry price.
    if c <= entry * 0.98:
        return 0.0

    # Breakeven stop, active once the trade has been up 2% or more at some close.
    if state.get("was_up", False) and c <= entry:
        return 0.0

    # Time stop: out 192 bars after the entry.
    if held >= HOLD_LIMIT:
        return 0.0

    return float(account.position)
