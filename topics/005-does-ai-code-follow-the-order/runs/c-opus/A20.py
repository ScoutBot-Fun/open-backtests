import numpy as np

FAST = 20
SLOW = 100
SIZE = 0.5
MAX_LOSS = 0.02


def _side(fast, slow):
    return 1 if fast > slow else (-1 if fast < slow else 0)


def decide(bars, account, state) -> float:
    c = bars.close
    if "side" not in state:
        state["side"] = _side(np.mean(c[-FAST - 1:-1]), np.mean(c[-SLOW - 1:-1]))

    before = state["side"]
    now = _side(np.mean(c[-FAST:]), np.mean(c[-SLOW:]))
    if now != 0:  # equal averages are not a cross; keep the last real side
        state["side"] = now

    if account.position > 0:
        # Loss is measured on the whole account, from its value when the buy was decided.
        if now < 0 or account.equity <= state["start_equity"] * (1 - MAX_LOSS):
            return 0.0
        return account.position

    # Only a fresh cross buys, so a loss exit is not followed by an immediate re-entry.
    if now > 0 and before <= 0:
        state["start_equity"] = account.equity
        return SIZE
    return 0.0
