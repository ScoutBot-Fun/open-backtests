# 006 Preregistration: which wallets are worth copying?

Translated from the Chinese original of 2026-12-29 (Taipei), which was written before any copier return of these tests was computed. It was added to this repo on 2027-01-01, so the git history does not prove that order. Three numbers are left out and marked *[withheld]*: together with the public trades they would let anyone rebuild lists of single wallets.

Who would be paying us? The guess: some people know things that take minutes or hours to reach the price, and slow makers pay them. Those are the wallets to look for, not the fastest ones.

## Data and costs
- Public Polymarket trades, 2026-05-01 to 2026-12-20, without the up/down rounds that last minutes.
- Signal: the first time a wallet's net buying in a market reaches $100. A wallet needs at least *[withheld]* settled events in the *[withheld]* days before the month. Features use only what was known before the month began.
- Copier's price: 2 to 30 seconds after the signal, the first second in which others bought at least $10 as takers; we take the highest price of that second. No price cap. Between 0.05 and 0.95.
- Costs: the Polymarket fee plus 0.45%. Held to settlement. Each side of a market counts once per type. Events are resampled whole.
- Wallet features: own return and its t-value, return of its copiers, markets a day, share of maker orders, share of sales, order size, active hours, main category and league, average price, age. Signal features: category, league, price, how far the price had already moved.

## Tests
- **A, types.** All single features and all pairs. A type is selected if July to October shows at least 300 events, an average of 5% or more, two standard errors above zero, and 3 of 4 positive months. Every selected type is then checked on November 1 to December 20. Confirmed means 5% or more and two standard errors above zero. The same is done with wallet features shuffled between wallets, to see what luck gives.
- **B, model.** LightGBM trained on July to September; October sets the number of trees and the threshold (top 10% of predictions). November and December are looked at once. Same bar.
- **C, holders.** Strong wallets hold to settlement, so buying a little later might still pay. Strong: own past return above zero and a t-value in the top *[withheld]* of the month. Holding: sales under 5% of traded value, at most half of it as maker. Primary: strong holders, November and December, same bar.
- **D, another market of the same match** (written after A to C, before computing D and E). If a strong wallet buys in one market of a match, buy the related side of another market whose price has not moved more than 1 cent. Pairs of market types need a correlation of at least 0.4 over 200 matches, July to September. Same bar. Control: weak wallets, the lower half by t-value.
- **E, copying later.** The same market 5-15 minutes, 1-2 hours and 24-26 hours after the signal. Three windows, so three standard errors above zero are required.

## Deviations
- "Who pays whom" (`who_pays.py`) is descriptive and had no preregistered test.
- After seeing these results we also looked at some market categories separately. Some cuts looked better than the 5% bar, as some will when many are tried, but none is confirmed on new data. We leave the numbers out because they were picked after looking and we are still testing them.
- The first run of 2026-12-29 selected 3 of 6,652 types and confirmed none. This rerun from the raw data finds a few more eligible wallets in November and December: 4 of 6,651 selected, none confirmed. No verdict changed.
