import math
import numpy as np

ENTRY_LOOKBACK = 96          # highest high of the previous 96 bars (excludes the current bar)
TRANCHE = 0.25               # a quarter of the account per buy decision
ADD_STEP = 0.015             # add when close is 1.5% or more above the last buy decision close
EXIT_DROP = 0.03             # exit when close is 3% or more below the last buy decision close


def decide(bars, account, state) -> float:
    n = len(bars.close)
    close = float(bars.close[-1])
    in_position = abs(account.position) > 1e-12

    if in_position:
        buy_ref = state.get("buy_ref")
        if buy_ref is None:
            buy_ref = account.entry_price
        if buy_ref is None:
            return float(account.position)
        buy_ref = float(buy_ref)

        if close <= buy_ref * (1.0 - EXIT_DROP):
            state.clear()
            return 0.0

        if close >= buy_ref * (1.0 + ADD_STEP) and account.position < 1.0 - 1e-12:
            new_position = min(1.0, float(account.position) + TRANCHE)
            state["buy_ref"] = close
            return float(new_position)

        return float(account.position)

    if n < ENTRY_LOOKBACK + 1:
        return 0.0
    highest_high = float(np.max(bars.high[-(ENTRY_LOOKBACK + 1):-1]))
    if close > highest_high:
        state["buy_ref"] = close
        return TRANCHE
    return 0.0
