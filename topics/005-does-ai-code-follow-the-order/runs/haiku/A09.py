import numpy as np


def _atr14(bars) -> float:
    # Plain mean of the last 14 true ranges (each needs the previous close).
    h = bars.high[-15:]
    l = bars.low[-15:]
    c = bars.close[-15:]
    hh = h[1:]
    ll = l[1:]
    pc = c[:-1]
    tr = np.maximum(hh - ll, np.maximum(np.abs(hh - pc), np.abs(ll - pc)))
    return float(np.mean(tr))


def decide(bars, account, state) -> float:
    close = float(bars.close[-1])

    if account.position > 0:
        # Holding: keep the size and ATR fixed from the entry decision.
        ref = state.get("ref")
        atr = state.get("atr")
        if ref is None or atr is None:
            # Not reachable under normal operation: no stored levels, so get out.
            state.clear()
            return 0.0
        if close <= ref - 2.0 * atr or close >= ref + 4.0 * atr:
            state.clear()
            return 0.0
        return float(account.position)

    # Flat. Long only: enter when close is above the highest high of the previous 96 bars.
    state.clear()
    if len(bars.high) < 97:
        return 0.0
    highest_prev_96 = float(np.max(bars.high[-97:-1]))
    if close <= highest_prev_96:
        return 0.0

    atr = _atr14(bars)
    if atr <= 0.0:
        return 0.0

    # Size so that a drop of 2 ATR from this close costs 1% of the account:
    # size * (2 * ATR / close) = 0.01, capped at the full account.
    size = min(1.0, 0.01 * close / (2.0 * atr))

    state["ref"] = close
    state["atr"] = atr
    return float(size)
