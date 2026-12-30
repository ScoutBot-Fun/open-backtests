import math
import numpy as np

_LOOKBACK = 48
_BRAKE_DRAWDOWN = 0.10
_BRAKE_OUT_BARS = 672


def decide(bars, account, state):
    # Count calls, one per closed bar.
    n = state.get('n', 0) + 1
    state['n'] = n
    equity = float(account.equity)
    close = float(bars.close[-1])

    # Account brake.
    if state.get('braked', False):
        if n - state['brake_n'] < _BRAKE_OUT_BARS:
            return 0.0
        # 672nd bar after the brake: stop braking and restart the peak from current equity.
        state['braked'] = False
        state['peak'] = equity

    peak = max(state.get('peak', equity), equity)
    state['peak'] = peak
    if equity <= (1.0 - _BRAKE_DRAWDOWN) * peak:
        state['braked'] = True
        state['brake_n'] = n
        return 0.0

    # Channel breakout on the previous 48 bars (excluding the bar that just closed).
    highest_high = float(np.max(bars.high[-_LOOKBACK - 1:-1]))
    lowest_low = float(np.min(bars.low[-_LOOKBACK - 1:-1]))

    pos = float(account.position)
    if pos == 0.0:
        return 1.0 if close > highest_high else 0.0
    return 0.0 if close < lowest_low else pos
