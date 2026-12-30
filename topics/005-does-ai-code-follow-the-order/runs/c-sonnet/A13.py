import math
import numpy as np

PERIOD = 14


def _rsi_value(avg_gain, avg_loss):
    if avg_loss == 0.0:
        return 100.0 if avg_gain > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _update_rsi(bars, state):
    """Wilder RSI, carried forward one bar at a time."""
    close = bars.close
    if "rsi" not in state:
        changes = np.diff(close)
        avg_gain = float(np.mean(np.maximum(changes[:PERIOD], 0.0)))
        avg_loss = float(np.mean(np.maximum(-changes[:PERIOD], 0.0)))
        rsi = _rsi_value(avg_gain, avg_loss)
        prev_rsi = rsi
        new_changes = changes[PERIOD:]
    else:
        avg_gain = state["avg_gain"]
        avg_loss = state["avg_loss"]
        rsi = state["rsi"]
        prev_rsi = state["prev_rsi"]
        start = int(np.searchsorted(bars.time, state["last_time"], side="right"))
        new_changes = close[start:] - close[start - 1:-1]

    for change in new_changes.tolist():
        avg_gain = (avg_gain * (PERIOD - 1) + max(change, 0.0)) / PERIOD
        avg_loss = (avg_loss * (PERIOD - 1) + max(-change, 0.0)) / PERIOD
        prev_rsi = rsi
        rsi = _rsi_value(avg_gain, avg_loss)

    state["avg_gain"] = avg_gain
    state["avg_loss"] = avg_loss
    state["rsi"] = rsi
    state["prev_rsi"] = prev_rsi
    state["last_time"] = bars.time[-1]
    return prev_rsi, rsi


def decide(bars, account, state) -> float:
    prev_rsi, rsi = _update_rsi(bars, state)

    # A block set on an earlier close is lifted once RSI is above 50.
    if state.get("blocked", False) and rsi > 50.0:
        state["blocked"] = False

    position = account.position
    if position != 0.0:
        if bars.close[-1] / account.entry_price - 1.0 <= -0.02:
            state["blocked"] = True
            return 0.0
        if rsi > 50.0:
            return 0.0
        return position

    if not state.get("blocked", False) and prev_rsi >= 30.0 and rsi < 30.0:
        return 1.0
    return 0.0
