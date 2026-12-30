import math
import numpy as np

_PERIOD = 14


def _rsi_from_avgs(avg_gain, avg_loss):
    if avg_loss == 0.0:
        return 100.0 if avg_gain > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _update_rsi(state, bars):
    """Wilder RSI(14), updated incrementally.

    The first call seeds the averages from the history (one pass only).
    Every later call processes just the newest close-to-close change.
    Returns (rsi at the bar that just closed, rsi at the bar before it).
    """
    close = bars.close
    if 'avg_gain' not in state:
        # Seed from history up to the bar before the newest one.
        diffs = np.diff(close[:-1])
        gains = np.maximum(diffs, 0.0)
        losses = np.maximum(-diffs, 0.0)
        avg_gain = float(np.mean(gains[:_PERIOD]))
        avg_loss = float(np.mean(losses[:_PERIOD]))
        for i in range(_PERIOD, len(diffs)):
            avg_gain = (avg_gain * (_PERIOD - 1) + float(gains[i])) / _PERIOD
            avg_loss = (avg_loss * (_PERIOD - 1) + float(losses[i])) / _PERIOD
        state['avg_gain'] = avg_gain
        state['avg_loss'] = avg_loss
        state['rsi_last'] = _rsi_from_avgs(avg_gain, avg_loss)

    # Newest change.
    change = float(close[-1]) - float(close[-2])
    gain = max(change, 0.0)
    loss = max(-change, 0.0)
    state['avg_gain'] = (state['avg_gain'] * (_PERIOD - 1) + gain) / _PERIOD
    state['avg_loss'] = (state['avg_loss'] * (_PERIOD - 1) + loss) / _PERIOD

    rsi_now = _rsi_from_avgs(state['avg_gain'], state['avg_loss'])
    rsi_prev = state['rsi_last']
    state['rsi_last'] = rsi_now
    return rsi_now, rsi_prev


def decide(bars, account, state):
    rsi, rsi_prev = _update_rsi(state, bars)
    pos = float(account.position)

    if pos == 0.0:
        # Re-entry lock after a 2% stop: wait for an RSI close above 50.
        if state.get('blocked', False) and rsi > 50.0:
            state['blocked'] = False
        if not state.get('blocked', False) and rsi_prev >= 30.0 and rsi < 30.0:
            return 1.0
        return 0.0

    # In a long trade.
    ret = float(bars.close[-1]) / float(account.entry_price) - 1.0
    if ret <= -0.02:
        state['blocked'] = True
        return 0.0
    if rsi > 50.0:
        return 0.0
    return pos
