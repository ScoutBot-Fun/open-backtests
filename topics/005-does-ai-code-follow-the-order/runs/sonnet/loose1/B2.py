"""B2: buy oversold Bitcoin, sell on recovery, with a daily loss stop.

Entry: RSI(14) below 30.
Exit: RSI(14) above 50.
Daily stop: when account equity is 3% or more below its value at the start of the
UTC day, close any position and do not enter again until the next day.
"""
import math
import numpy as np

RSI_BARS = 14
OVERSOLD = 30.0
RECOVERED = 50.0
DAY_LOSS = 0.03
SIZE = 1.0
DAY_MS = 86_400_000


def _rsi(close):
    change = np.diff(close[-RSI_BARS - 1:])
    gains = float(np.sum(change[change > 0]))
    losses = float(-np.sum(change[change < 0]))
    if gains + losses == 0.0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state) -> float:
    day = int(bars.time[-1]) // DAY_MS
    equity = float(account.equity)

    if state.get("day") != day:
        # The day starts from the equity at the last close of the previous day.
        state["day"] = day
        state["day_start"] = state.get("last_equity", equity)
        state["halted"] = False
    state["last_equity"] = equity

    if equity <= state["day_start"] * (1.0 - DAY_LOSS):
        state["halted"] = True
    if state["halted"]:
        return 0.0

    rsi = _rsi(bars.close)

    if account.position != 0.0:
        if rsi > RECOVERED:
            return 0.0
        return account.position

    if rsi < OVERSOLD:
        return SIZE
    return 0.0
