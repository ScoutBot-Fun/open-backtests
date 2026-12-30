import math
import numpy as np

BREAKOUT_BARS = 96      # entry: close above the highest high of the 96 bars before (one day)
EXIT_BARS = 48          # exit: close below the lowest low of the 48 bars before
ATR_BARS = 14
STOP_ATR = 3.0          # stop distance below the entry price, in ATRs
PLANNED_LOSS = 0.01     # share of the account lost if we get out exactly at the stop
MAX_POSITION = 0.25     # largest share of the account in one trade
FEE = 0.0005            # per fill


def signal_atr(bars):
    """Plain average of the last 14 true ranges, including the bar that just closed."""
    high = bars.high[-ATR_BARS:]
    low = bars.low[-ATR_BARS:]
    prev_close = bars.close[-ATR_BARS - 1:-1]
    true_range = np.maximum(high - low,
                            np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return float(np.mean(true_range))


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    # In a trade: get out, or hold the same size. Never enter on this bar.
    if account.position != 0.0:
        stop = account.entry_price - STOP_ATR * state["atr"]
        exit_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop or close < exit_low:
            return 0.0
        return account.position

    # Flat: look for a breakout.
    if not close > float(np.max(bars.high[-BREAKOUT_BARS - 1:-1])):
        return 0.0

    atr = signal_atr(bars)
    if not (math.isfinite(atr) and atr > 0.0):
        return 0.0

    # The fill price is not known yet, so this close stands in for it when sizing.
    # The stop itself is measured from the real fill price (above).
    stop_distance = STOP_ATR * atr / close
    # Loss per unit of position: the fall to the stop, the fee in, and the fee out at the stop price.
    loss_at_stop = stop_distance + FEE + FEE * max(0.0, 1.0 - stop_distance)

    state["atr"] = atr
    return min(PLANNED_LOSS / loss_at_stop, MAX_POSITION)
