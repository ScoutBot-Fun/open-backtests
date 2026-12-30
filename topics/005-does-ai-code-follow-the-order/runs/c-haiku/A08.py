import math
import numpy as np

ENTRY_LOOKBACK = 48          # lowest low of the previous 48 bars (excludes the current bar)
EXIT_MA_BARS = 20            # 20-bar average of closing prices, including the bar just closed
MAX_HOLD_BARS = 32           # time exit, counted in bars from the entry decision bar
ENTRY_FRACTION = 0.5         # half of the account


def decide(bars, account, state) -> float:
    n = len(bars.close)
    close = float(bars.close[-1])
    in_position = abs(account.position) > 1e-12

    if in_position:
        if "entry_index" not in state:
            state["entry_index"] = n - 1
        entry_index = state["entry_index"]
        ma = float(np.mean(bars.close[-EXIT_MA_BARS:]))
        bars_held = (n - 1) - entry_index
        if close > ma or bars_held >= MAX_HOLD_BARS:
            state.pop("entry_index", None)
            return 0.0
        return float(account.position)

    if n < ENTRY_LOOKBACK + 1:
        return 0.0
    lowest_low = float(np.min(bars.low[-(ENTRY_LOOKBACK + 1):-1]))
    if close < lowest_low:
        state["entry_index"] = n - 1
        return ENTRY_FRACTION
    return 0.0
