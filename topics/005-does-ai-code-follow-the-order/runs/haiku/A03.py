import numpy as np


def decide(bars, account, state):
    # Breakout with a 4% trailing stop from the highest high since entry.
    # Entry: close above the highest high of the previous 96 bars (bar just closed excluded).
    # Exit: close 4% or more below the highest high seen since entry. The highs are counted
    #       from the first bar at whose close the position is held (the bar after the signal).
    close = bars.close
    high = bars.high

    if account.position == 0:
        # Flat: reset the trailing high and look for an entry.
        state['hh'] = None
        if close[-1] > np.max(high[-97:-1]):
            return 1.0
        return 0.0

    # Holding: update the highest high since entry, including the current bar.
    prev_hh = state.get('hh')
    if prev_hh is None:
        hh = float(high[-1])
    else:
        hh = max(prev_hh, float(high[-1]))
    state['hh'] = hh

    if close[-1] <= 0.96 * hh:
        state['hh'] = None
        return 0.0
    return account.position
