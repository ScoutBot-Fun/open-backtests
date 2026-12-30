import math
import numpy as np


def _rsi(closes):
    """RSI over all close-to-close changes in `closes` (15 closes = 14 changes)."""
    d = np.diff(closes)
    gains = float(d[d > 0].sum())
    losses = float(-d[d < 0].sum())
    if gains + losses == 0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state) -> float:
    c = bars.close
    if len(c) < 16:
        return account.position

    rsi = _rsi(c[-15:])
    pos = account.position

    if pos != 0.0:
        entry = account.entry_price
        if entry is not None and c[-1] <= entry * 0.98:
            state["wait_for_50"] = True
            return 0.0
        if rsi > 50:
            return 0.0
        return pos

    # Flat: this close is later than the one that triggered any stop.
    if state.get("wait_for_50", False):
        if rsi > 50:
            state["wait_for_50"] = False
        return 0.0

    if rsi < 30 and _rsi(c[-16:-1]) >= 30:
        return 1.0
    return 0.0
