"""B2: buy oversold, sell the recovery, stop for the day at -3%.

Entry: RSI(14) below 30, fully long.
Exit:  RSI(14) above 50.
Daily limit: when account equity is down 3% or more from the end of the previous
UTC day (open position included), close everything and stay flat until the next
UTC day.
"""
import numpy as np

RSI_BARS = 14
OVERSOLD = 30.0
RECOVERED = 50.0
DAILY_LOSS_LIMIT = 0.03
POSITION = 1.0
DAY_MS = 86_400_000


def _rsi(close):
    changes = np.diff(close[-RSI_BARS - 1:])
    gains = float(changes[changes > 0].sum())
    losses = float(-changes[changes < 0].sum())
    if gains + losses == 0.0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state) -> float:
    equity = float(account.equity)
    day = int(bars.time[-1]) // DAY_MS

    if state.get("day") != day:
        state["day"] = day
        # Equity at the last close of the previous day (now, on the first call).
        state["day_start_equity"] = state.get("last_equity", equity)
        state["halted"] = False
    state["last_equity"] = equity

    if equity <= state["day_start_equity"] * (1.0 - DAILY_LOSS_LIMIT):
        state["halted"] = True
    if state["halted"]:
        return 0.0

    rsi = _rsi(bars.close)

    if account.position != 0.0:
        return 0.0 if rsi > RECOVERED else account.position

    return POSITION if rsi < OVERSOLD else 0.0
