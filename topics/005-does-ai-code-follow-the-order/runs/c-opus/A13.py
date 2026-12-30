import numpy as np

N = 14
BUY_BELOW = 30.0
EXIT_ABOVE = 50.0
STOP = 0.02


def _rsi(gain, loss):
    total = gain + loss
    return 50.0 if total == 0 else 100.0 * gain / total


def _update_rsi(close, state):
    """Wilder RSI(14): full history on the first call, one step per call after."""
    if "gain" not in state:
        diffs = np.diff(close)
        up = np.where(diffs > 0, diffs, 0.0)
        down = np.where(diffs < 0, -diffs, 0.0)
        gain = float(np.mean(up[:N]))
        loss = float(np.mean(down[:N]))
        prev = _rsi(gain, loss)
        for u, d in zip(up[N:].tolist(), down[N:].tolist()):
            prev = _rsi(gain, loss)
            gain = (gain * (N - 1) + u) / N
            loss = (loss * (N - 1) + d) / N
    else:
        gain, loss = state["gain"], state["loss"]
        prev = _rsi(gain, loss)
        diff = float(close[-1]) - float(close[-2])
        gain = (gain * (N - 1) + max(diff, 0.0)) / N
        loss = (loss * (N - 1) + max(-diff, 0.0)) / N
    state["gain"], state["loss"] = gain, loss
    return prev, _rsi(gain, loss)


def decide(bars, account, state):
    close = bars.close
    if len(close) < N + 2:
        return account.position

    prev, rsi = _update_rsi(close, state)

    # Unlock before looking at the stop, so only a later close can unlock.
    if state.get("locked", False) and rsi > EXIT_ABOVE:
        state["locked"] = False

    if account.position > 0:
        entry = account.entry_price
        if entry is not None and float(close[-1]) <= entry * (1 - STOP):
            state["locked"] = True
            return 0.0
        if rsi > EXIT_ABOVE:
            return 0.0
        return account.position

    crossed_below = prev >= BUY_BELOW and rsi < BUY_BELOW
    if crossed_below and not state.get("locked", False):
        return 1.0
    return 0.0
