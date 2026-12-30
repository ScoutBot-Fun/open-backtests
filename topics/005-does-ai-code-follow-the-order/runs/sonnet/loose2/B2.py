"""B2: buy Bitcoin when oversold, sell on recovery, with a daily loss halt.

Entry: RSI(14) below 30.
Exit: RSI(14) at 50 or above.
Daily halt: account equity 3% or more below where it ended the previous UTC day:
go flat and take no new trades until the next day.
"""
import math

import numpy as np

RSI_BARS = 14
OVERSOLD = 30.0
RECOVERED = 50.0
DAY_LOSS_LIMIT = 0.03
SIZE = 0.5
DAY_MS = 86_400_000


def _rsi(close):
    changes = np.diff(close[-RSI_BARS - 1:])
    gains = float(np.sum(changes[changes > 0]))
    losses = float(-np.sum(changes[changes < 0]))
    if gains + losses == 0.0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state) -> float:
    day = int(bars.time[-1]) // DAY_MS

    if state.get("day") != day:
        # Baseline is the equity at the last close of the previous day.
        state["day"] = day
        state["day_start"] = state.get("last_equity", account.equity)
        state["halted"] = False
    state["last_equity"] = account.equity

    if account.equity <= state["day_start"] * (1.0 - DAY_LOSS_LIMIT):
        state["halted"] = True

    if state["halted"]:
        return 0.0

    rsi = _rsi(bars.close)

    if account.position != 0.0:
        if rsi >= RECOVERED:
            return 0.0
        return account.position

    if rsi < OVERSOLD:
        return SIZE
    return 0.0
