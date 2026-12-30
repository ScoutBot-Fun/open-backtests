import math
import numpy as np

BREAKOUT_LOOKBACK = 96    # bars before the signal bar (one day of 15-minute bars)
EXIT_LOOKBACK = 48        # bars before the exit bar, for the lowest low
ATR_PERIOD = 14
STOP_ATR_MULT = 3.0       # stop distance = 3 * ATR(14) on the signal bar
RISK_FRACTION = 0.01      # plan to lose 1% of account at the stop, fees included
FEE = 0.0005              # 0.05% per side
MAX_POSITION = 0.25       # never more than 25% of account in one trade


def _atr(high, low, close, period):
    # Plain average of the last `period` true ranges.
    h = high[-(period + 1):]
    l = low[-(period + 1):]
    c = close[-(period + 1):]
    prev_c = c[:-1]
    tr = np.maximum(
        h[1:] - l[1:],
        np.maximum(np.abs(h[1:] - prev_c), np.abs(l[1:] - prev_c)),
    )
    return float(np.mean(tr))


def decide(bars, account, state):
    close = bars.close
    high = bars.high
    low = bars.low
    holding = abs(account.position) > 1e-12

    if holding:
        # Exit checks run on the bar that just closed; the order fills at the next open.
        stop = state.get("stop", -math.inf)
        exit_low = float(np.min(low[-(EXIT_LOOKBACK + 1):-1]))
        if close[-1] < stop or close[-1] < exit_low:
            state.clear()
            return 0.0  # exit; no new entry on this same bar
        return account.position  # hold, size unchanged during the trade

    # Flat: look for a breakout on the bar that just closed.
    state.clear()
    if len(close) < BREAKOUT_LOOKBACK + 1:
        return 0.0

    prior_high = float(np.max(high[-(BREAKOUT_LOOKBACK + 1):-1]))
    if close[-1] <= prior_high:
        return 0.0

    atr = _atr(high, low, close, ATR_PERIOD)
    entry_est = float(close[-1])  # actual fill is the next open, unknown now
    if entry_est <= 0 or not (atr > 0):
        return 0.0

    stop_dist = STOP_ATR_MULT * atr
    stop_frac = stop_dist / entry_est
    # Size so that a stop-out loses RISK_FRACTION of equity, including the
    # round-trip fee (one fee on entry, one on exit).
    size = min(MAX_POSITION, RISK_FRACTION / (stop_frac + 2.0 * FEE))
    if size <= 0:
        return 0.0

    state["entry_est"] = entry_est
    state["stop"] = entry_est - stop_dist
    state["size"] = size
    return float(size)
