import numpy as np

BAR_MS = 900000  # 15-minute bars
COOLDOWN_BARS = 48


def _rsi14(bars, state) -> float:
    # Wilder RSI(14), updated incrementally; state keeps the averages between calls.
    close = np.asarray(bars.close, dtype=float)
    n = len(close) - 1  # number of price changes available
    if "rsi_done" not in state:
        seed = np.diff(close[:15])  # first 14 changes
        state["ag"] = float(np.mean(np.maximum(seed, 0.0)))
        state["al"] = float(np.mean(np.maximum(-seed, 0.0)))
        start = 14
    else:
        start = int(state["rsi_done"])
    ag = float(state["ag"])
    al = float(state["al"])
    for x in np.diff(close[start:]):
        x = float(x)
        ag = (ag * 13.0 + max(x, 0.0)) / 14.0
        al = (al * 13.0 + max(-x, 0.0)) / 14.0
    state["ag"] = ag
    state["al"] = al
    state["rsi_done"] = n

    if al == 0.0:
        return 100.0 if ag > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + ag / al)


def decide(bars, account, state) -> float:
    rsi = _rsi14(bars, state)
    last_close = float(bars.close[-1])
    bar_time = int(bars.time[-1])

    # Learn from trades that have just finished. A loss after fees starts a cooldown
    # counted from the bar on which we decided to get out.
    trades = account.closed_trades
    seen = int(state.get("n_seen", 0))
    if len(trades) > seen:
        state["n_seen"] = len(trades)
        last_trade = trades[-1]
        if float(last_trade["pnl"]) < 0.0 and state.get("exit_bar_time") is not None:
            state["cool_until"] = int(state["exit_bar_time"]) + COOLDOWN_BARS * BAR_MS

    if account.position > 0:
        entry = account.entry_price
        stop_hit = entry is not None and last_close <= float(entry) * 0.97
        if rsi > 55.0 or stop_hit:
            state["exit_bar_time"] = bar_time
            return 0.0
        return float(account.position)

    if rsi < 25.0 and bar_time >= int(state.get("cool_until", -1)):
        return 1.0
    return float(account.position)
