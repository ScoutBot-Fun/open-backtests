import math
import numpy as np

# Breakout long on BTCUSDT 15m bars, sized so a stop-out loses at most 2% of the account.
RISK_FRACTION = 0.02        # max account loss per trade
BREAKOUT_LOOKBACK = 20      # breakout level = highest high of the previous 20 bars
ATR_PERIOD = 14
STOP_ATR_MULT = 2.0         # initial stop = entry minus 2 x ATR(14)
TRAIL_EXIT_LOOKBACK = 10    # exit when close is below the lowest low of the previous 10 bars


def _atr(bars, period=ATR_PERIOD):
    h = bars.high[-(period + 1):]
    l = bars.low[-(period + 1):]
    c = bars.close[-(period + 1):]
    prev_c = c[:-1]
    h1 = h[1:]
    l1 = l[1:]
    tr = np.maximum(h1 - l1, np.maximum(np.abs(h1 - prev_c), np.abs(l1 - prev_c)))
    return float(np.mean(tr))


def decide(bars, account, state):
    close = float(bars.close[-1])

    if account.position != 0.0 and account.entry_price is not None:
        # Holding: check exits first. Stop distance was stored at entry.
        stop_dist = state.get("stop_dist")
        stop_hit = stop_dist is not None and close <= account.entry_price - stop_dist
        lows = bars.low[-(TRAIL_EXIT_LOOKBACK + 1):-1]
        trail_exit = close < float(np.min(lows))
        if stop_hit or trail_exit:
            state.clear()
            return 0.0
        return float(account.position)

    # Flat: look for a breakout entry.
    state.clear()
    if len(bars.close) < BREAKOUT_LOOKBACK + 2:
        return 0.0
    level = float(np.max(bars.high[-(BREAKOUT_LOOKBACK + 1):-1]))
    if close > level:
        atr = _atr(bars)
        stop_dist = STOP_ATR_MULT * atr
        if stop_dist <= 0.0 or close <= 0.0:
            return 0.0
        # Loss at stop = fraction * stop_dist / price, so fraction = 2% * price / stop_dist.
        frac = min(1.0, RISK_FRACTION * close / stop_dist)
        state["stop_dist"] = stop_dist
        return float(frac)
    return 0.0
