import numpy as np

# A20: half-size long on a 20/100 bar average cross up, out on cross down or when the
# account is 2% or more below its equity at the decision close.

FAST = 20
SLOW = 100
SIZE = 0.5
STOP = 0.02


def decide(bars, account, state) -> float:
    close = bars.close
    cur = len(close) - 1
    if cur < SLOW + 1:
        return 0.0

    fast_now = float(np.mean(close[-FAST:]))
    fast_prev = float(np.mean(close[-FAST - 1:-1]))
    slow_now = float(np.mean(close[-SLOW:]))
    slow_prev = float(np.mean(close[-SLOW - 1:-1]))
    diff_now = fast_now - slow_now
    diff_prev = fast_prev - slow_prev
    cross_up = diff_prev <= 0.0 and diff_now > 0.0
    cross_down = diff_prev >= 0.0 and diff_now < 0.0

    if account.position > 0:
        eq0 = state.get("decision_equity")
        if eq0 is None:
            eq0 = float(account.equity)
            state["decision_equity"] = eq0
        if float(account.equity) <= float(eq0) * (1.0 - STOP) or cross_down:
            state.clear()
            return 0.0
        return float(account.position)

    state.clear()
    if cross_up:
        state["decision_equity"] = float(account.equity)
        return SIZE
    return 0.0
