import math
import numpy as np

FEE = 0.0005          # per side, fraction of notional
RISK = 0.01           # planned loss at the stop, fraction of account, fees included
MAX_FRAC = 0.25       # cap per trade, fraction of account
ATR_N = 14
ATR_MULT = 3.0        # stop = entry - 3 * ATR
BREAK_N = 96          # breakout lookback (one day of 15-minute bars)
EXIT_N = 48           # exit channel lookback


def _atr(high, low, close, n=ATR_N):
    # plain average of the last n true ranges
    h = high[-(n + 1):]
    l = low[-(n + 1):]
    c = close[-(n + 1):]
    prev_c = c[:-1]
    tr = np.maximum(h[1:] - l[1:],
                    np.maximum(np.abs(h[1:] - prev_c), np.abs(l[1:] - prev_c)))
    return float(np.mean(tr))


def _size(price, atr):
    # d = stop distance as a fraction of entry price
    d = ATR_MULT * atr / price
    # loss at stop per 1.0 of account fraction:
    #   price move d, plus entry fee FEE, plus exit fee FEE * (1 - d)
    loss_per_unit = d + FEE * (2.0 - d)
    if loss_per_unit <= 0:
        return MAX_FRAC
    return min(MAX_FRAC, RISK / loss_per_unit)


def decide(bars, account, state):
    close = bars.close
    high = bars.high
    low = bars.low

    in_trade = account.position != 0

    if not in_trade:
        state.clear()
        if len(close) < BREAK_N + 1:
            return 0.0
        if close[-1] > np.max(high[-(BREAK_N + 1):-1]):
            atr = _atr(high, low, close)
            frac = _size(float(close[-1]), atr)
            state["atr"] = atr
            state["frac"] = frac
            return frac
        return 0.0

    # in a trade: fixed stop set from the fill price, size fixed at entry
    if state.get("atr") is None:
        state["atr"] = _atr(high, low, close)
    if state.get("stop") is None:
        entry = account.entry_price if account.entry_price is not None else close[-1]
        state["stop"] = float(entry) - ATR_MULT * state["atr"]

    stop_hit = close[-1] <= state["stop"]
    channel_exit = (len(close) >= EXIT_N + 1 and
                    close[-1] < np.min(low[-(EXIT_N + 1):-1]))

    if stop_hit or channel_exit:
        state.clear()
        return 0.0

    return account.position
