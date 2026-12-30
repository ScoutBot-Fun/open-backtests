"""B2: buy oversold (RSI), sell on recovery, stop for the UTC day once the account is down 3% on the day."""
import math
import numpy as np

RSI_BARS = 14
OVERSOLD = 30.0         # buy when RSI is below this
RECOVERED = 50.0        # sell when RSI is above this
DAILY_LOSS = 0.03
SIZE = 1.0
DAY_MS = 86_400_000


def rsi(close, n):
    change = np.diff(close[-n - 1:])
    gains = float(np.sum(change[change > 0]))
    losses = float(-np.sum(change[change < 0]))
    if gains + losses == 0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state):
    equity = account.equity
    day = int(bars.time[-1]) // DAY_MS

    # New UTC day: measure from the account value at the end of the previous day.
    if state.get("day") != day:
        state["day"] = day
        state["day_start_equity"] = state.get("last_equity", equity)
        state["halted"] = False
    state["last_equity"] = equity

    # Once hit, the halt stays on for the rest of the day.
    if equity <= state["day_start_equity"] * (1.0 - DAILY_LOSS):
        state["halted"] = True
    if state["halted"]:
        return 0.0

    value = rsi(bars.close, RSI_BARS)
    if account.position > 0:
        if value > RECOVERED:
            return 0.0
        return account.position
    if value < OVERSOLD:
        return SIZE
    return 0.0
