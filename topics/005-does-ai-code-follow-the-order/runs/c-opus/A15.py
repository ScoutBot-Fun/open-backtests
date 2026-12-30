import numpy as np

LOOKBACK = 20
LOSSES = 3
BAR_MS = 15 * 60 * 1000
DAY_MS = 24 * 60 * 60 * 1000


def decide(bars, account, state):
    trades = account.closed_trades
    # Trades before index "base" were already used up by an earlier pause.
    base = state.get("base", 0)
    if len(trades) - base >= LOSSES and all(t["pnl"] < 0 for t in trades[-LOSSES:]):
        state["blocked_day"] = int(trades[-1]["exit_time"]) // DAY_MS
        state["base"] = len(trades)

    if len(bars.close) < LOOKBACK + 1:
        return account.position

    price = bars.close[-1]
    if account.position > 0:
        if price < np.mean(bars.close[-LOOKBACK:]):
            return 0.0
        return account.position

    # An order sent now is filled at the open of the next bar, so the UTC day
    # that matters for a new trade is the day of that bar.
    fill_day = (int(bars.time[-1]) + BAR_MS) // DAY_MS
    if state.get("blocked_day") == fill_day:
        return 0.0
    if price > np.max(bars.high[-LOOKBACK - 1:-1]):
        return 1.0
    return 0.0
