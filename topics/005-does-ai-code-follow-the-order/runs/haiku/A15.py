import math
import numpy as np

DAY_MS = 86400000


def decide(bars, account, state) -> float:
    close = bars.close
    high = bars.high
    pos = float(account.position)
    c = float(close[-1])
    day = int(bars.time[-1]) // DAY_MS
    trades = account.closed_trades

    # Three consecutive losing trades (after the last clean slate) block new entries
    # for the rest of the day in which the third one closed.
    clean_after = state.get('clean_after', 0)
    if len(trades) >= 3:
        last3 = trades[-3:]
        if all(float(t['pnl']) < 0.0 for t in last3) and int(last3[0]['exit_time']) >= clean_after:
            trig_day = int(last3[-1]['exit_time']) // DAY_MS
            state['block_day'] = trig_day
            # from the next UTC day on, only trades closed after that count
            state['clean_after'] = (trig_day + 1) * DAY_MS

    blocked = state.get('block_day') == day

    sma20 = float(np.mean(close[-20:]))  # average price over the last 20 bars

    if pos != 0.0:
        # holding: exit when close is below the 20-bar average price
        if c < sma20:
            return 0.0
        return pos

    # flat: enter fully long when close is above the highest high of the previous 20 bars
    upper = float(np.max(high[-21:-1]))
    if c > upper and not blocked:
        return 1.0
    return 0.0
