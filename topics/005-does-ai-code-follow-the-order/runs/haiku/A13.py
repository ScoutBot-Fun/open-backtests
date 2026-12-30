import math
import numpy as np


def _rsi(closes):
    # closes: the 15 closes that give the 14 close-to-close changes, oldest first
    d = np.diff(closes)
    g = float(np.sum(d[d > 0]))
    l = float(-np.sum(d[d < 0]))
    if g + l == 0.0:
        return 50.0
    return 100.0 * g / (g + l)


def decide(bars, account, state) -> float:
    close = bars.close
    pos = float(account.position)
    c = float(close[-1])

    rsi_now = _rsi(close[-15:])
    rsi_prev = _rsi(close[-16:-1])

    # Re-arm after a 2% stop-out: RSI above 50 at a later close (not the stop bar itself)
    if state.get('blocked', False) and rsi_now > 50.0:
        state['blocked'] = False

    cross_below_30 = rsi_prev >= 30.0 and rsi_now < 30.0

    if pos != 0.0:
        entry = account.entry_price
        ret = (c / float(entry) - 1.0) if entry is not None else 0.0

        # trade down 2% or more: stop out and block re-entry until RSI > 50 again
        if ret <= -0.02:
            state['blocked'] = True
            return 0.0

        # RSI above 50: out
        if rsi_now > 50.0:
            return 0.0

        return pos

    # flat: enter fully long on RSI crossing below 30, unless blocked
    if cross_below_30 and not state.get('blocked', False):
        return 1.0
    return 0.0
