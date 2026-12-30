import numpy as np

# A19: two-way breakout on 96-bar extremes, half the account per side. Trailing stop 3%
# from the best close since entry (highest for longs, lowest for shorts). A trail exit
# falls through to the entry check, so it can reverse on the same bar.

LOOKBACK = 96
SIZE = 0.5
TRAIL = 0.03


def decide(bars, account, state) -> float:
    close = bars.close
    high = bars.high
    low = bars.low
    cur = len(close) - 1
    last = float(close[-1])
    pos = float(account.position)

    if pos != 0.0:
        side = 1 if pos > 0 else -1
        if state.get("side") != side:
            # First bar whose close we hold: start the extreme from this close.
            state["side"] = side
            state["ext"] = last
        elif side > 0:
            state["ext"] = max(float(state["ext"]), last)
        else:
            state["ext"] = min(float(state["ext"]), last)

        ext = float(state["ext"])
        if side > 0:
            trail_hit = last <= ext * (1.0 - TRAIL)
        else:
            trail_hit = last >= ext * (1.0 + TRAIL)
        if not trail_hit:
            return pos
        state.clear()

    else:
        state.clear()

    if cur < LOOKBACK + 1:
        return 0.0
    if last > float(np.max(high[-(LOOKBACK + 1):-1])):
        return SIZE
    if last < float(np.min(low[-(LOOKBACK + 1):-1])):
        return -SIZE
    return 0.0
