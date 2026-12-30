"""B2: buy Bitcoin when oversold, sell on recovery; down 3% on the day = no trading until tomorrow (UTC)."""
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
    gain = float(np.sum(change[change > 0]))
    loss = float(-np.sum(change[change < 0]))
    if gain + loss == 0.0:
        return 50.0
    return 100.0 * gain / (gain + loss)


def decide(bars, account, state) -> float:
    equity = float(account.equity)
    day = int(bars.time[-1]) // DAY_MS

    if state.get("day") != day:
        # The day starts from the equity at the previous day's last close.
        state["day_start_equity"] = state.get("last_equity", equity)
        state["day"] = day
        state["halted"] = False
    state["last_equity"] = equity

    # Open losses count. Once hit, the halt holds all day even if equity comes back.
    if equity <= state["day_start_equity"] * (1.0 - DAY_LOSS):
        state["halted"] = True
    if state["halted"]:
        return 0.0

    rsi = _rsi(bars.close)
    if account.position != 0.0:
        return 0.0 if rsi > RECOVERED else account.position
    return SIZE if rsi < OVERSOLD else 0.0
