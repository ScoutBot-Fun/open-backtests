import math
import numpy as np

_DAY_MS = 86400000
_BAR_MS = 15 * 60 * 1000
_ENTRY_LOOKBACK = 20
_EXIT_MA = 20
_LOSS_STREAK = 3


def decide(bars, account, state):
    # Track consecutive losing trades from trades closed since the last call.
    trades = account.closed_trades
    seen = state.get('seen', 0)
    for t in trades[seen:]:
        if float(t['pnl']) < 0.0:
            state['losses'] = state.get('losses', 0) + 1
        else:
            state['losses'] = 0
        if state['losses'] >= _LOSS_STREAK:
            # Lock for the rest of the UTC day in which the third loss closed.
            # The streak restarts from zero, so later trades count afresh.
            state['lock_day'] = int(t['exit_time']) // _DAY_MS
            state['losses'] = 0
    state['seen'] = len(trades)

    # Day of the bar that the next order would fill on.
    next_day = (int(bars.time[-1]) + _BAR_MS) // _DAY_MS
    lock_day = state.get('lock_day')
    if lock_day is not None and next_day > lock_day:
        state['lock_day'] = None
        lock_day = None
    locked = lock_day is not None and next_day == lock_day

    close = float(bars.close[-1])
    highest_high = float(np.max(bars.high[-_ENTRY_LOOKBACK - 1:-1]))
    average_price = float(np.mean(bars.close[-_EXIT_MA:]))

    pos = float(account.position)
    if pos == 0.0:
        if locked:
            return 0.0
        return 1.0 if close > highest_high else 0.0
    return 0.0 if close < average_price else pos
