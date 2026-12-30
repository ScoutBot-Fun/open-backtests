import math
import numpy as np

# Order D1: long-only 96-bar breakout on BTCUSDT 15-minute bars.
# Parameters taken from the order text.
BREAKOUT_BARS = 96      # highest high of the 96 bars before the signal bar
EXIT_BARS = 48          # lowest low of the 48 bars before the bar
ATR_PERIOD = 14         # plain average of the last 14 true ranges
STOP_ATR_MULT = 3.0     # stop = entry - 3 * ATR measured on the signal bar
RISK_FRACTION = 0.01    # lose 1% of account if the stop is hit, fees included
MAX_FRACTION = 0.25     # never more than 25% of the account in one trade
FEE = 0.0005            # 0.05% per side


def _atr(high, low, close, n):
    # True range needs the previous close, so take n + 1 closes.
    h = high[-n:]
    lo = low[-n:]
    prev_close = close[-n - 1:-1]
    tr = np.maximum(h - lo, np.maximum(np.abs(h - prev_close), np.abs(lo - prev_close)))
    return float(np.mean(tr))


def decide(bars, account, state):
    high = bars.high
    low = bars.low
    close = bars.close
    last_close = float(close[-1])

    holding = abs(account.position) > 1e-12

    if holding:
        # Rule 4: all checks run on the bar close; the exit fills at the next open.
        if 'atr' not in state or account.entry_price is None:
            # Cannot compute the stop without the signal-bar ATR: stay conservative and go flat.
            state.clear()
            return 0.0

        stop = account.entry_price - STOP_ATR_MULT * state['atr']
        exit_low = float(np.min(low[-EXIT_BARS - 1:-1]))

        if last_close <= stop or last_close < exit_low:
            # Rule 7: exit and do not re-enter on the same bar.
            state.clear()
            return 0.0

        # Rule 7: size does not change during a trade.
        return account.position

    # Flat: look for a new breakout signal.
    if len(close) < max(BREAKOUT_BARS + 2, ATR_PERIOD + 2):
        return 0.0

    prior_high = float(np.max(high[-BREAKOUT_BARS - 1:-1]))
    if not last_close > prior_high:
        return 0.0

    atr = _atr(high, low, close, ATR_PERIOD)
    if not math.isfinite(atr) or atr <= 0.0:
        return 0.0

    # Rule 5 and 6: size so a stop-out loses RISK_FRACTION, fees included.
    # Stop distance as a fraction of price, plus the round-trip fee (in and out).
    stop_distance = STOP_ATR_MULT * atr / last_close
    loss_per_unit = stop_distance + 2.0 * FEE
    fraction = min(MAX_FRACTION, RISK_FRACTION / loss_per_unit)

    state['atr'] = atr
    state['signal_time'] = int(bars.time[-1])
    return float(fraction)
