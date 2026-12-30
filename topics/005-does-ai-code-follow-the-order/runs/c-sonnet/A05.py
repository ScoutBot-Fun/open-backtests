import math
import numpy as np

BAR = 900000
N = 14


def _rsi(bars, state):
    """Wilder RSI(14), seeded on the first call and then updated bar by bar."""
    c = bars.close
    if "gain" not in state:
        d = np.diff(c)
        gain = float(np.mean(np.maximum(d[:N], 0.0)))
        loss = float(np.mean(np.maximum(-d[:N], 0.0)))
        for x in d[N:].tolist():
            gain = (gain * (N - 1) + max(x, 0.0)) / N
            loss = (loss * (N - 1) + max(-x, 0.0)) / N
    else:
        x = float(c[-1] - c[-2])
        gain = (state["gain"] * (N - 1) + max(x, 0.0)) / N
        loss = (state["loss"] * (N - 1) + max(-x, 0.0)) / N
    state["gain"] = gain
    state["loss"] = loss
    if loss == 0.0:
        return 100.0 if gain > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + gain / loss)


def _cooling_down(bars, account):
    if not account.closed_trades:
        return False
    last = account.closed_trades[-1]
    if last["pnl"] >= 0:
        return False
    exit_bar = last["exit_time"] - last["exit_time"] % BAR
    # Closed bars counting the exit bar as the first.
    count = len(bars.time) - int(np.searchsorted(bars.time, exit_bar, side="left"))
    return count < 48


def decide(bars, account, state) -> float:
    rsi = _rsi(bars, state)

    if account.position > 0:
        stopped = account.entry_price is not None and bars.close[-1] <= account.entry_price * 0.97
        if rsi > 55 or stopped:
            return 0.0
        return account.position

    if rsi < 25 and not _cooling_down(bars, account):
        return 1.0
    return 0.0
