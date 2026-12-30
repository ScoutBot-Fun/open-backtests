import math
import numpy as np

BRAKE_BARS = 672


def decide(bars, account, state) -> float:
    close = bars.close
    high = bars.high
    low = bars.low
    pos = float(account.position)
    c = float(close[-1])
    equity = float(account.equity)
    i = len(close) - 1  # index of the bar that just closed

    if 'peak' not in state:
        state['peak'] = equity

    # Account brake: stay out until the 672nd bar after the brake bar.
    brake_until = state.get('brake_until')
    if brake_until is not None:
        if i < brake_until:
            return 0.0
        # the 672nd bar: restart the highest account value from the account value then
        state['brake_until'] = None
        state['peak'] = equity

    if equity > state['peak']:
        state['peak'] = equity

    # Brake trigger: account 10% or more below its highest close so far
    if equity <= 0.9 * state['peak']:
        state['brake_until'] = i + BRAKE_BARS
        return 0.0

    upper = float(np.max(high[-49:-1]))  # highest high of the previous 48 bars
    lower = float(np.min(low[-49:-1]))   # lowest low of the previous 48 bars

    if pos == 0.0:
        if c > upper:
            return 1.0
        return 0.0

    # holding: exit when close is below the lowest low of the previous 48 bars
    if c < lower:
        return 0.0
    return pos
