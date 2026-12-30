import numpy as np

FAST = 20
SLOW = 100
TAKE = 0.03
STOP = 0.02


def _side(close):
    """1 if the fast average is above the slow one, -1 if below, 0 if equal."""
    diff = float(np.mean(close[-FAST:])) - float(np.mean(close[-SLOW:]))
    return 1 if diff > 0 else (-1 if diff < 0 else 0)


def decide(bars, account, state):
    close = bars.close
    if len(close) < SLOW + 1:
        return account.position

    if "side" not in state:
        state["side"] = _side(close[:-1])
    prev = state["side"]
    now = _side(close)
    if now != 0:
        state["side"] = now  # remember the last side that was not a tie
    cross_up = prev == -1 and now == 1

    pos = account.position
    if pos > 0:
        if now == -1:
            return 0.0
        entry = account.entry_price
        if entry is not None:
            price = float(close[-1])
            if price <= entry * (1 - STOP):
                return 0.0
            # A position of 1.0 means the half has not been sold yet.
            if pos > 0.75 and price >= entry * (1 + TAKE):
                return 0.5
        return pos

    return 1.0 if cross_up else 0.0
