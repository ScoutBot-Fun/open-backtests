import math
import numpy as np

# Wilder smoothing weights for RSI(14), oldest first. Beyond 500 bars the
# remaining weight is negligible.
LOOKBACK = 500
WEIGHTS = (13.0 / 14.0) ** np.arange(LOOKBACK - 1, -1, -1)
COOLDOWN_BARS = 48


def rsi14(close):
    delta = np.diff(close[-(LOOKBACK + 1):])
    w = WEIGHTS[-len(delta):]
    gain = float(np.dot(np.maximum(delta, 0.0), w))
    loss = float(np.dot(np.maximum(-delta, 0.0), w))
    total = gain + loss
    if total == 0.0:
        return 50.0
    return 100.0 * gain / total


def decide(bars, account, state) -> float:
    rsi = rsi14(bars.close)

    if account.position > 0:
        state["was_long"] = True
        if rsi > 55:
            return 0.0
        if account.entry_price is not None and bars.close[-1] <= account.entry_price * 0.97:
            return 0.0
        return account.position

    if state.get("was_long"):
        # First call after getting out: the bar that just closed is the one
        # at whose open the exit was filled.
        state["was_long"] = False
        lost = bool(account.closed_trades) and account.closed_trades[-1]["pnl"] < 0
        state["loss_exit_bar"] = int(bars.time[-1]) if lost else None

    exit_bar = state.get("loss_exit_bar")
    if exit_bar is not None:
        # Counting the exit bar as the first, this must be at least the 48th.
        if int(bars.time[-COOLDOWN_BARS]) < exit_bar:
            return 0.0
        state["loss_exit_bar"] = None

    if rsi < 25:
        return 1.0
    return 0.0
