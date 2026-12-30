import numpy as np

# A16: breakout long on 96-bar high, with a -2% stop, a stop-to-entry after a +2% excursion,
# and a time exit 192 bars after the fill bar.

ENTRY_LOOKBACK = 96
STOP_LOSS = 0.02
TRAIL_TRIGGER = 0.02
MAX_HOLD_BARS = 192


def decide(bars, account, state) -> float:
    close = bars.close
    high = bars.high
    cur = len(close) - 1
    last = float(close[-1])

    if account.position > 0:
        entry = account.entry_price
        if entry is None:
            entry = last
        entry = float(entry)
        # Index of the bar whose open filled the position (first bar we hold at its close).
        fill_idx = state.setdefault("fill_idx", cur)

        if last >= entry * (1.0 + TRAIL_TRIGGER):
            state["was_up_2pct"] = True

        exit_now = False
        if last <= entry * (1.0 - STOP_LOSS):
            exit_now = True
        elif state.get("was_up_2pct", False) and last <= entry:
            exit_now = True
        elif (cur + 1) - fill_idx >= MAX_HOLD_BARS:
            # Exit fills at the open of bar cur+1, which is 192 bars after the fill bar.
            exit_now = True

        if exit_now:
            state.clear()
            return 0.0
        return float(account.position)

    state.clear()
    if cur < ENTRY_LOOKBACK + 1:
        return 0.0
    breakout_level = float(np.max(high[-(ENTRY_LOOKBACK + 1):-1]))
    if last > breakout_level:
        return 1.0
    return 0.0
