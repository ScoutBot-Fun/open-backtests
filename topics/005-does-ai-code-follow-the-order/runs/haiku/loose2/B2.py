import math
import numpy as np

# B2: Buy Bitcoin when it's oversold and sell when it recovers.
# If I'm down 3% on the day, stop trading until tomorrow.
#
# Oversold: RSI(14) below 30. Enter full long, only when flat.
# Recovered: RSI(14) above 50. Exit to flat.
# Day loss: "the day" is the UTC calendar day. The equity seen on the first call of a day is the
#   day's starting equity. If equity falls to 97% or less of it, the account is flat and no new
#   entries happen until the next UTC day (the equality is included, as in "at least").

RSI_N = 14
OVERSOLD = 30.0
RECOVERED = 50.0
DAY_LOSS = 0.03
MS_PER_DAY = 86_400_000


def _rsi(close, n):
    diffs = np.diff(close[-(n + 1):])
    gains = float(np.sum(diffs[diffs > 0]))
    losses = float(-np.sum(diffs[diffs < 0]))
    if gains + losses == 0.0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state):
    close = bars.close
    last = float(close[-1])
    day_key = int(bars.time[-1]) // MS_PER_DAY

    if state.get("day") != day_key:
        state["day"] = day_key
        state["day_start_equity"] = float(account.equity)

    if float(account.equity) <= (1.0 - DAY_LOSS) * state["day_start_equity"]:
        state["halt_day"] = day_key

    halted = state.get("halt_day") == day_key
    rsi = _rsi(close, RSI_N)

    if account.position > 0:
        if halted or rsi > RECOVERED:
            return 0.0
        return account.position

    if halted:
        return 0.0

    if math.isfinite(rsi) and rsi < OVERSOLD:
        return 1.0

    return 0.0
