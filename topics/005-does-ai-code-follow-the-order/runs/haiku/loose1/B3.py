import math
import numpy as np

# B3: trend-following, long only, on BTCUSDT 15m bars.
# Trend: SMA(50) crossing above SMA(200) opens a full long (crossing rule, not just "above").
# Trailing stop: exit when close falls 4% below the highest close since entry.
# Trend exit: SMA(50) crosses below SMA(200).
# Anti-overtrading: after any exit, no new entry for 96 bars (one day).

FAST = 50
SLOW = 200
TRAIL = 0.04
BAR_MS = 15 * 60 * 1000
COOLDOWN_BARS = 96


def _exit(bars, state):
    state.clear()
    state["cooldown_until"] = int(bars.time[-1]) + COOLDOWN_BARS * BAR_MS
    return 0.0


def decide(bars, account, state):
    closes = bars.close
    last = float(closes[-1])
    fast_now = float(np.mean(closes[-FAST:]))
    slow_now = float(np.mean(closes[-SLOW:]))
    fast_prev = float(np.mean(closes[-FAST - 1:-1]))
    slow_prev = float(np.mean(closes[-SLOW - 1:-1]))

    if account.position > 0.0:
        peak = max(float(state.get("peak", last)), last)
        state["peak"] = peak
        if last <= peak * (1.0 - TRAIL):
            return _exit(bars, state)
        if fast_prev >= slow_prev and fast_now < slow_now:
            return _exit(bars, state)
        return float(account.position)

    # Flat.
    state.pop("peak", None)
    if int(bars.time[-1]) < state.get("cooldown_until", 0):
        return 0.0
    if fast_prev <= slow_prev and fast_now > slow_now:
        state["peak"] = last
        return 1.0
    return 0.0
