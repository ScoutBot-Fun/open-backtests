import numpy as np

FAST = 50
SLOW = 200
SIZE = 0.5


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

    if prev == -1 and now == 1:
        return SIZE
    if prev == 1 and now == -1:
        return -SIZE
    return account.position
