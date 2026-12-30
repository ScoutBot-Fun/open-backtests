"""B2: buy oversold Bitcoin, sell on recovery, stop for the day at -3%.

Entry: RSI(14) below 30, full size.
Exit:  RSI(14) at least 55.
Daily limit: if account equity is 3% or more below where the day started
(equity at the previous day's last close), go flat and take no new trades
until the next UTC day.
"""
import math
import numpy as np

RSI_BARS = 14
OVERSOLD = 30.0
RECOVERED = 55.0
DAILY_LOSS = 0.03
SIZE = 1.0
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
    equity = float(account.equity)

    if state.get("day") != day:
        state["day"] = day
        state["day_start_equity"] = state.get("last_equity", equity)
        state["stopped"] = False
    state["last_equity"] = equity

    if equity <= state["day_start_equity"] * (1.0 - DAILY_LOSS):
        state["stopped"] = True
    if state["stopped"]:
        return 0.0

    rsi = _rsi(bars.close)

    if account.position > 0:
        if rsi >= RECOVERED:
            return 0.0
        return account.position

    if rsi < OVERSOLD:
        return SIZE
    return 0.0
