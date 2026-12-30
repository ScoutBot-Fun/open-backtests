import math
import numpy as np


def _rsi(closes):
    # closes: 15 values, giving the last 14 close-to-close changes
    changes = np.diff(closes)
    gains = float(np.sum(changes[changes > 0]))
    losses = float(-np.sum(changes[changes < 0]))
    if gains + losses == 0.0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state) -> float:
    close = bars.close
    price = float(close[-1])

    rsi = _rsi(close[-15:])
    prev_rsi = _rsi(close[-16:-1])

    # Lift the block once RSI is above 50 at a close later than the stop-out.
    # This runs before the exit rules, so the stop-out bar itself cannot lift it.
    if state.get("blocked", False) and rsi > 50.0:
        state["blocked"] = False

    position = account.position

    if position > 0.0:
        stopped = price <= account.entry_price * 0.98
        if stopped:
            state["blocked"] = True
            return 0.0
        if rsi > 50.0:
            return 0.0
        return position

    crossed_below = prev_rsi >= 30.0 and rsi < 30.0
    if crossed_below and not state.get("blocked", False):
        return 1.0
    return 0.0
