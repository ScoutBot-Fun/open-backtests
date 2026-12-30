import math
import numpy as np


DAY_MS = 86_400_000


def decide(bars, account, state) -> float:
    # Process newly finished trades
    trades = account.closed_trades
    seen = state.get("seen", 0)
    streak = state.get("streak", 0)
    for i in range(seen, len(trades)):
        trade = trades[i]
        if trade["pnl"] < 0:
            streak += 1
        else:
            streak = 0
        if streak == 3:
            # Pause for the day the third loser closed, then start a clean slate
            state["blocked_day"] = int(trade["exit_time"]) // DAY_MS
            streak = 0
    state["seen"] = len(trades)
    state["streak"] = streak

    close = bars.close
    price = float(close[-1])
    position = account.position

    if position > 0.0:
        if price < float(np.mean(close[-20:])):
            return 0.0
        return position

    today = int(bars.time[-1]) // DAY_MS
    if state.get("blocked_day") == today:
        return 0.0

    if price > float(np.max(bars.high[-21:-1])):
        return 1.0
    return 0.0
