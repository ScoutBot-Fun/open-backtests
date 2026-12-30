import numpy as np


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        # Holding: the reference is the closing price at which we last decided to buy.
        last_buy = state.get("last_buy", account.entry_price)
        units = state.get("units", 1)

        # Close the whole position when price closes 3% or more below that reference.
        if close <= last_buy * 0.97:
            state.clear()
            return 0.0

        # Add a quarter when price closes 1.5% or more above that reference, up to the full account.
        if close >= last_buy * 1.015 and units < 4:
            units += 1
            state["units"] = units
            state["last_buy"] = close
            return float(units * 0.25)

        return float(account.position)

    # Flat: start with a quarter when close is above the highest high of the previous 96 bars.
    if len(bars.high) < 97:
        return 0.0
    highest_prev_96 = float(np.max(bars.high[-97:-1]))
    if close > highest_prev_96:
        state["units"] = 1
        state["last_buy"] = close
        return 0.25
    return 0.0
