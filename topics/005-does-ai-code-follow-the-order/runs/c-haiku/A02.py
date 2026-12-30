import numpy as np


def decide(bars, account, state) -> float:
    # 20-bar vs 100-bar moving average of close (simple averages).
    close = np.asarray(bars.close, dtype=float)
    last_close = float(close[-1])

    fast_now = float(np.mean(close[-20:]))
    slow_now = float(np.mean(close[-100:]))
    fast_prev = float(np.mean(close[-21:-1]))
    slow_prev = float(np.mean(close[-101:-1]))

    cross_up = fast_prev <= slow_prev and fast_now > slow_now
    cross_down = fast_prev >= slow_prev and fast_now < slow_now

    if account.position > 0:
        entry = account.entry_price
        stop_hit = entry is not None and last_close <= float(entry) * 0.97
        if cross_down or stop_hit:
            return 0.0
        return float(account.position)

    if cross_up:
        return 1.0
    return float(account.position)
