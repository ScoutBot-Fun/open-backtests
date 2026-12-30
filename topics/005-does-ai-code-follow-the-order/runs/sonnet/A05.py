import math
import numpy as np


def rsi14(close) -> float:
    d = np.diff(close[-15:])
    gain = float(np.sum(d[d > 0]))
    loss = float(-np.sum(d[d < 0]))
    if gain + loss == 0:
        return 50.0
    return 100.0 * gain / (gain + loss)


def decide(bars, account, state) -> float:
    rsi = rsi14(bars.close)
    if account.position != 0:
        if rsi > 55 or bars.close[-1] <= account.entry_price * (1.0 - 0.03):
            return 0.0
        return account.position

    if account.closed_trades:
        last = account.closed_trades[-1]
        if last["pnl"] < 0:
            exit_index = int(np.searchsorted(bars.time, last["exit_time"], side="right")) - 1
            # the exit bar counts as bar 1
            if len(bars.time) - exit_index < 48:
                return 0.0

    if rsi < 25:
        return 1.0
    return 0.0
