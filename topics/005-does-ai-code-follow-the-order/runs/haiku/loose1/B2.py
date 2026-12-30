import math
import numpy as np

# B2: RSI mean-reversion long on BTCUSDT 15m bars.
# Entry: RSI(14) below 30 (oversold), flat only, full size 1.0.
# Exit: RSI(14) crosses above 50 (recovery), per the house crossing rule.
# Daily stop: if account equity is down 3% or more versus the equity at the first call of the
#             UTC day, flatten and do not trade until the next UTC day.

RSI_PERIOD = 14
OVERSOLD = 30.0
RECOVERY = 50.0
DAILY_STOP = 0.03
MS_PER_DAY = 86400000


def _rsi(closes):
    # closes: RSI_PERIOD + 1 closes, oldest first (RSI_PERIOD close-to-close changes).
    deltas = np.diff(closes)
    gains = float(np.sum(deltas[deltas > 0]))
    losses = float(-np.sum(deltas[deltas < 0]))
    if gains + losses == 0.0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state):
    # Reset the daily baseline when a new UTC day starts (bar belongs to the day it opens in).
    day = int(bars.time[-1]) // MS_PER_DAY
    if state.get("day") != day:
        state["day"] = day
        state["day_start_equity"] = float(account.equity)
        state["halted"] = False

    if not state.get("halted"):
        if account.equity <= state["day_start_equity"] * (1.0 - DAILY_STOP):
            state["halted"] = True

    if state.get("halted"):
        # Stop trading for the rest of the day: flat, no new entries.
        return 0.0

    closes = bars.close
    rsi_now = _rsi(closes[-(RSI_PERIOD + 1):])

    if account.position != 0.0:
        rsi_prev = _rsi(closes[-(RSI_PERIOD + 2):-1])
        if rsi_prev <= RECOVERY and rsi_now > RECOVERY:
            return 0.0
        return float(account.position)

    if rsi_now < OVERSOLD:
        return 1.0
    return 0.0
