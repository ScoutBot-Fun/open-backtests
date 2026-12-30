import math
import numpy as np

DAY_MS = 86_400_000


def decide(bars, account, state) -> float:
    # Three losing trades in a row, counted since the last pause, block the
    # rest of the UTC day in which the third one was closed.
    trades = account.closed_trades
    total = len(trades)
    if total - state.get("counted_from", 0) >= 3 and all(
        t["pnl"] < 0 for t in trades[-3:]
    ):
        state["blocked_day"] = int(trades[-1]["exit_time"]) // DAY_MS
        state["counted_from"] = total

    pos = account.position
    c = bars.close
    if len(c) < 21:
        return pos

    price = c[-1]
    if pos != 0.0:
        if price < c[-20:].mean():
            return 0.0
        return pos

    blocked_day = state.get("blocked_day")
    if blocked_day is not None and int(bars.time[-1]) // DAY_MS <= blocked_day:
        return 0.0

    if price > bars.high[-21:-1].max():
        return 1.0
    return 0.0
