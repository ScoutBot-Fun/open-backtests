"""B3: follow the Bitcoin trend, long only, with a trailing stop and few trades."""
import math
import numpy as np

FAST_BARS = 200             # about 2 days
SLOW_BARS = 800             # about 8 days
TRAIL = 0.04                # exit 4% below the highest close since entry
COOLDOWN_MS = 86_400_000    # wait 24 hours after an exit before buying again
SIZE = 1.0


def decide(bars, account, state) -> float:
    if len(bars.close) < SLOW_BARS:
        return account.position

    close = float(bars.close[-1])
    fast = float(np.mean(bars.close[-FAST_BARS:]))
    slow = float(np.mean(bars.close[-SLOW_BARS:]))

    if account.position != 0.0:
        peak = max(state.get("peak", account.entry_price), close)
        state["peak"] = peak
        if close <= peak * (1.0 - TRAIL) or fast < slow:
            return 0.0
        return account.position

    state.pop("peak", None)

    if account.closed_trades:
        if int(bars.time[-1]) - int(account.closed_trades[-1]["exit_time"]) < COOLDOWN_MS:
            return 0.0

    if fast > slow and close > fast:
        return SIZE
    return 0.0
