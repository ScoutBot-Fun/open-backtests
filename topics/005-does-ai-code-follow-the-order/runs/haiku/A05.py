import numpy as np


QUARTER_MS = 900000  # one 15-minute bar in ms


def _rsi14(close):
    # RSI(14) over the last 14 close-to-close changes.
    d = np.diff(close[-15:])
    gains = float(np.sum(d[d > 0]))
    losses = float(-np.sum(d[d < 0]))
    if gains + losses == 0:
        return 50.0
    return 100.0 * gains / (gains + losses)


def decide(bars, account, state):
    # Long on oversold RSI, with a 3% stop and a cooldown after a losing trade.
    # Entry (flat only): RSI(14) below 25, and the cooldown has ended.
    # Exit: RSI(14) above 55, or the trade is down 3% or more from entry_price (exit wins).
    # Cooldown: after a trade that ends with a loss after fees, no new trade until the 48th bar
    #   counting the bar in which the exit was filled as bar 1. The exit is decided at bar t and
    #   filled in bar t+1, so the earliest allowed decision bar is t+48.
    close = bars.close
    t_now = int(bars.time[-1])

    # Detect newly closed trades and start the cooldown if one lost money.
    trades = account.closed_trades
    seen = state.get('seen', 0)
    if len(trades) > seen:
        for trade in trades[seen:]:
            if trade['pnl'] < 0 and state.get('exit_t') is not None:
                state['cool_until'] = state['exit_t'] + 48 * QUARTER_MS
        state['seen'] = len(trades)

    rsi = _rsi14(close)

    if account.position == 0:
        cool_until = state.get('cool_until')
        if cool_until is not None and t_now < cool_until:
            return 0.0
        if rsi < 25:
            return 1.0
        return 0.0

    # Holding: check exits. Remember the decision bar time for the cooldown.
    if rsi > 55 or close[-1] <= account.entry_price * 0.97:
        state['exit_t'] = t_now
        return 0.0
    return account.position
