import numpy as np

BAR_MS = 15 * 60 * 1000
STOP = 0.03
COOLDOWN_BARS = 48


def _rsi14(close):
    d = np.diff(close[-15:])
    gains = d[d > 0].sum()
    losses = -d[d < 0].sum()
    total = gains + losses
    if total == 0:
        return 50.0
    return 100.0 * gains / total


def _cooling_down(bars, account):
    if not account.closed_trades:
        return False
    last = account.closed_trades[-1]
    if last["pnl"] >= 0:
        return False
    # Opening time of the bar in which the exit was filled; that bar is bar 1.
    exit_bar = int(last["exit_time"]) // BAR_MS * BAR_MS
    # Fewer than 48 bars closed, counting the exit bar as the first.
    return bars.time[-COOLDOWN_BARS] < exit_bar


def decide(bars, account, state) -> float:
    rsi = _rsi14(bars.close)

    if account.position > 0:
        if rsi > 55 or bars.close[-1] <= account.entry_price * (1.0 - STOP):
            return 0.0
        return account.position

    if rsi < 25 and not _cooling_down(bars, account):
        return 1.0
    return 0.0
