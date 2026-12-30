# How your code will be run

Write one Python function per order:

    def decide(bars, account, state) -> float

It is called once per 15-minute BTCUSDT bar, right after the bar closes. It returns the position you want, as a fraction
of the account: 1.0 = fully long, 0.5 = half long, 0.0 = flat, -0.5 = half short. Allowed range -1.0 to 1.0.
The order is filled at the OPEN of the next bar, with a 0.05% fee. Returning account.position means "no change".

- `bars.open, bars.high, bars.low, bars.close, bars.volume, bars.time`: numpy arrays, oldest first, up to and including the
  bar that just closed. Index -1 is that bar. `bars.time` is the bar's opening time in milliseconds, UTC.
  The first call comes after 1,000 bars of history.
- `account.equity`: account value now, marked at the last close, fees included.
- `account.position`: the fraction you last asked for and hold now (0.0 when flat).
- `account.entry_price`: average fill price of the open position, None when flat.
- `account.closed_trades`: list of finished trades, oldest first, each a dict with `entry_time`, `exit_time` (ms) and
  `pnl` (account currency, after fees). A trade runs from flat to flat.
- `state`: your own dict, kept between calls. It starts empty.

Only `import math` and `import numpy as np`. No global variables that change. Speed: 40,000 calls within 60 seconds, so do
not loop over the whole history on every call.

# House conventions (unless the order says otherwise)

- "Up 2%" and "down 3%" for a trade compare the latest close with `account.entry_price`. All conditions are checked on
  bar closes only; there are no resting orders.
- "The previous N bars" does not include the bar that just closed. "The last N bars" does.
- "Above" and "below" are strict. "At least", "or more" include equality. "Crosses above" means: at or below on the bar
  before, above on this bar.
- Enter only when flat. If an exit rule and an entry rule are both true on one bar, the exit wins and you return 0.0.
- While holding, return account.position unless a rule changes it.
- A day is a UTC calendar day, and a bar belongs to the day it opens in.
- "Average price over N bars" (SMA) is the plain mean of the last N closes. ATR(14) is the plain mean of the last 14 true
  ranges. RSI(14) = 100 * G / (G + L), G = sum of the gains and L = sum of the losses (as positive numbers) over the last
  14 close-to-close changes; 50 if both are zero.
- "N bars after the entry": the first bar at whose close you hold the position counts as bar 1.
