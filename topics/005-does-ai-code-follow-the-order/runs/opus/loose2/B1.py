"""B1: long-only breakout, sized so a stopped-out trade should cost no more than 2% of the account."""
import math
import numpy as np

ENTRY_BARS = 192        # breakout: close above the high of the previous 2 days
EXIT_BARS = 96          # exit: close below the low of the previous 1 day
ATR_BARS = 14
STOP_ATR = 3.0          # stop distance below the entry price, in ATRs
MAX_RISK = 0.02         # most of the account to lose on one trade
FEES = 0.001            # 0.05% in + 0.05% out
SLIPPAGE = 0.01         # allowance for a close / next open beyond the stop
FALLBACK_STOP = 0.01    # only used if the stored stop is missing


def atr(bars, n):
    high = bars.high[-n:]
    low = bars.low[-n:]
    prev_close = bars.close[-n - 1:-1]
    true_range = np.maximum(high - low,
                            np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return float(np.mean(true_range))


def decide(bars, account, state):
    close = float(bars.close[-1])

    if account.position > 0:
        # The stop is measured from the real fill price, so an entry gap does not add risk.
        stop_price = account.entry_price * (1.0 - state.get("stop_dist", FALLBACK_STOP))
        exit_low = float(np.min(bars.low[-EXIT_BARS - 1:-1]))
        if close <= stop_price or close < exit_low:
            return 0.0
        return account.position

    if len(bars.close) < ENTRY_BARS + 1:
        return 0.0

    breakout_high = float(np.max(bars.high[-ENTRY_BARS - 1:-1]))
    if close > breakout_high:
        stop_dist = STOP_ATR * atr(bars, ATR_BARS) / close
        if not math.isfinite(stop_dist) or stop_dist <= 0:
            return 0.0
        state["stop_dist"] = stop_dist
        return min(1.0, MAX_RISK / (stop_dist + FEES + SLIPPAGE))
    return 0.0
