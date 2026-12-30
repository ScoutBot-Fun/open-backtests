import math
import numpy as np

ENTRY_BARS = 96        # breakout lookback: one day of 15-minute bars
EXIT_BARS = 48         # exit-low lookback
ATR_BARS = 14
STOP_ATR = 3.0         # stop distance in ATRs
RISK = 0.01            # planned loss at the stop, fees included
MAX_POSITION = 0.25    # largest share of the account in one trade
FEE = 0.0005           # per fill


def _atr(bars):
    """Plain average of the last 14 true ranges, including the bar that just closed."""
    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(high, prev_close) - np.minimum(low, prev_close)
    return float(np.mean(true_range))


def decide(bars, account, state):
    close = float(bars.close[-1])

    # In a trade: get out or leave the size alone. Never enter on this bar.
    if account.position != 0.0:
        stop = account.entry_price - STOP_ATR * state["signal_atr"]
        exit_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop or close < exit_low:
            return 0.0
        return account.position

    # Flat: look for a close above the high of the previous 96 bars.
    if close <= float(np.max(bars.high[-ENTRY_BARS - 1:-1])):
        return 0.0

    atr = _atr(bars)
    state["signal_atr"] = atr

    # The fill price is not known yet, so size from the signal bar's close.
    # Loss per unit of position = price drop + entry fee + exit fee at the stop.
    drop = STOP_ATR * atr / close
    loss_at_stop = drop + FEE + FEE * (1.0 - drop)
    return min(RISK / loss_at_stop, MAX_POSITION)
