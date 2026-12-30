import numpy as np


def decide(bars, account, state) -> float:
    close = bars.close
    last_close = float(close[-1])

    if account.position > 0:
        # Holding half the account. The first bar at whose close we hold counts as bar 1.
        state["held"] = state.get("held", 0) + 1
        sma20 = float(np.mean(close[-20:]))
        if last_close > sma20 or state["held"] >= 32:
            state["held"] = 0
            return 0.0
        return float(account.position)

    # Flat: buy half the account when close is below the lowest low of the previous 48 bars.
    state["held"] = 0
    if len(bars.low) < 49:
        return 0.0
    lowest_prev_48 = float(np.min(bars.low[-49:-1]))
    if last_close < lowest_prev_48:
        return 0.5
    return 0.0
