import math
import numpy as np

ENTRY_BARS = 96      # breakout: highest high of the 96 bars before the signal bar
EXIT_BARS = 48       # exit: lowest low of the 48 bars before the current bar
ATR_BARS = 14
STOP_ATR = 3.0       # stop distance in ATRs
PLANNED_LOSS = 0.01  # planned loss at the stop, fees included
FEE = 0.0005         # per side
MAX_SIZE = 0.25      # largest share of the account in one trade


def _atr(bars):
    """Plain average of the last 14 true ranges, including the bar that just closed."""
    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    tr = np.maximum(high - low,
                    np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return float(np.mean(tr))


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    # In a trade: look only for an exit. An entry signal on this bar is ignored.
    if account.position != 0.0:
        stop = account.entry_price - STOP_ATR * state["signal_atr"]
        exit_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop or close < exit_low:
            return 0.0
        return account.position  # size never changes during a trade

    # Flat: look for a breakout.
    if len(bars.close) < ENTRY_BARS + 1:
        return 0.0
    if not close > float(np.max(bars.high[-ENTRY_BARS - 1:-1])):
        return 0.0

    atr = _atr(bars)
    if not math.isfinite(atr) or atr <= 0.0:
        return 0.0

    # The fill price is not known yet, so the signal close stands in for it here.
    # The stop itself is measured from the real entry price (above).
    drop = STOP_ATR * atr / close
    loss_per_unit = drop + FEE + FEE * (1.0 - drop)  # price loss + fee in + fee out
    state["signal_atr"] = atr
    return min(PLANNED_LOSS / loss_per_unit, MAX_SIZE)
