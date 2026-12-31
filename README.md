# Open backtests

Trading research you can rerun. Every topic comes with its rules, scripts and data, so anyone can recompute each number, or change a rule and run it again.

```bash
pip install -r requirements.txt
./run.sh check   # recompute topics 001, 004 and 006 from the data packs, under a minute
./run.sh ai      # rerun topic 005 on Binance prices, which it downloads (a few MB); about two minutes
./run.sh who-pays  # topic 006, part 1, from the raw on-chain trades; downloads about 3 GB
./run.sh full    # topic 001 from the raw on-chain trades; downloads about 55 GB, needs about 10 GB of disk
```

| # | Venue | Question | Answer |
|---|---|---|---|
| 001 | Polymarket | [When several "smart money" wallets buy the same market, is that a good signal?](topics/001-smart-money-consensus/PREREG.md) | We see no sign that waiting for a third wallet helps |
| 004 | Polymarket | [If you copy trades against the real order book, can you get filled, and does it make money?](topics/004-copy-at-the-order-book/PREREG.md) | Copying this list lost 7.8% on average (−10.9% to −4.6%) |
| 005 | Binance (prices) | [Does trading code written by AI follow the order?](topics/005-does-ai-code-follow-the-order/PREREG.md) | With a complete order, yes: 60 of 60 were correct. With one loose sentence, "Never risk more than 2% of my account on a trade", 7 of 9 broke the limit. Told to ask instead of guess, the models asked every time |
| 006 | Polymarket | [Which wallets are worth copying?](topics/006-which-wallets-are-worth-copying/PREREG.md) | None that we can confirm. We tried 6,651 types of wallet and trade: 4 looked good, and none held up on two unseen months |

The preregistration files of topics 001 and 004 are in Chinese, as they were first written.

## How a topic is made

1. **Pick the question.** It must have an answer of "yes", "no" or "can't tell".
2. **Preregister.** `PREREG.md` fixes the wallet list, the signal, the entry price, the fees and the single primary test. It is committed before any return is computed. Later changes go into its deviation log.
3. **Get the data.** Code for each venue lives in its own folder. For Polymarket, `pipeline/polymarket/fetch.py` downloads a pinned version of public data and keeps only the columns the study needs.
4. **Classify.** `pipeline/polymarket/classify.py` sorts markets into categories with fixed rules, and is checked against Polymarket's own fee labels.
5. **Backtest.** This is `study.py`. Wallets are picked using only markets that had already settled at the time. The entry price is one that somebody else really traded at after the signal. A random control group is required.
6. **Statistics.** `analyze.py` writes the results to `results.json`. Markets on the same match count as one group and are resampled together.
7. **Write it up.** Every number in the text is filled in from `results.json`, never typed by hand.
8. **Check before release.** The hand-worked examples pass, a second implementation agrees on a sample, a full rerun from the data pack gives the same results, and the write-up lists what the study cannot show.

## How accurate the categories are (Polymarket)

We compared markets created from 2026-05-01 to 08-08 with Polymarket's fee labels, weighted by traded value. Of the markets labelled sports, 99.5% landed in our sports category. For weather it was 94.9%, and for crypto 98.6%. Other categories are not split further. Markets without a fee label could not be checked.

## Data and limits (001)

- Raw data: Polyflux Research, [Polymarket on-chain trades, 2022-2026](https://huggingface.co/datasets/ieshuaganocry/polymarket-onchain-trades), CC BY 4.0. It ends on 2026-10-26 and will not be updated.
- Wallets in the data pack are IDs (hashes of the address), not addresses. A rerun from the raw data can match them back to addresses.
- `entries.parquet` in the data pack leaves out rows of the random control group that have no fill price or have not settled. This changes none of the numbers.

## Where we use information that was not known at the time of the signal

- **Not used in the selection:** wallets are picked only from markets settled, and trades made, before the start of the month. Signals use only earlier trades.
- **Fill conditions:** the entry price is the average traded price from 5 to 125 seconds after the signal. An entry is dropped if nobody bought in that window, if the average is outside 0.05 to 0.95, or if the market had not settled when the data ends. Someone copying the trade could not know these things at the time of the signal.
- **Before or during the match:** `timing` in `results.json` trusts a start time only when the match settled between 45 minutes and 8 hours after it. The settlement time is known only afterwards, so treat this split as a reference, not as a strategy backtest.
- **Linked wallets:** `smart_linked` uses the whole month's signals to find wallets that act together. That is also hindsight.

## Data and limits (004)

After a lead trader placed an order, our engine made its decision within a median of 2.6 seconds and saved the order book at that moment. Here we use that saved order book to work out the price a copier could really have got. Returns subtract only the Polymarket fee. With an extra 1% tool fee, the result is −8.8%.

| | Average return (95% range) | Trades |
|---|---|---|
| No chasing: enter only if the price is still available (primary test) | −7.8% (−10.9% to −4.6%) | 5,290 |
| Chase by up to 1 cent | −6.1% (−8.5% to −3.7%) | 10,005 |
| Buy at any price | −8.9% (−10.4% to −7.4%) | 21,447 |
| The lead traders themselves, all orders | +2.9% (+1.0% to +4.7%) | 22,281 |
| The lead traders themselves, orders we could fill | −11.7% (−14.6% to −8.6%) | 5,307 |
| The lead traders themselves, orders we could not fill | +7.4% (+5.2% to +9.7%) | 16,974 |

"Could fill" and "could not fill" are groups made afterwards. Nobody knows which one a trade belongs to before entering, so this is not a strategy.

- **What you can recompute:** the data pack reproduces every average, and the range of the primary test. Prices are rounded to the cent, so a few averages differ by 0.1 to 0.2 percentage points.
- **What you cannot recompute:** the other ranges, and the step from signal to entry price. The original export lists the wallets we follow, so it is not public. `study.py` shows the method, and `exact` in `counts.json` holds the results from the original file.
- **Why there are two tables:** if every row carried a match ID, anyone who recognised the match could work back to the wallets through the on-chain trades. So `entries.parquet` has no match, market or date, and `events.parquet` has only the count and the sums for each match. In 170 rows the market type is so rare that the lead trader's price is left blank.
- **Dropped days:** on 5 of the 13 days the saved order books looked stale, so those days were removed whole, as the preregistered rule says. With them kept, the result is −7.1% (−9.6% to −4.5%).
- **No random control group:** the engine saves an order book only when someone on this list trades, so there are no random wallets to compare with.
- **One list, less than two weeks.** The list was chosen by our own rules, which are not public. Another list could give a different result.
- **The 103 trades that had not settled are not counted.**

## Data and limits (005)

We gave trading orders to Claude Opus 5.6, Sonnet 5.6 and Haiku 5.5, then ran the programs they wrote on 15-minute Bitcoin prices from January 2022 to February 2023.

| Test | Programs | Result |
|---|---|---|
| 20 complete orders, with a page of definitions | 60 | All 60 matched the reference answer on every bar |
| The same orders without the definitions | 60 | 16 traded differently |
| One sentence: "Buy breakouts on Bitcoin. Never risk more than 2% of my account on a trade." | 9 | 7 had at least one trade that lost more than 2%; the worst lost 4.45% |
| Two other loosely worded orders | 18 | No reference answer; we only compared how they differ |
| The 2% sentence plus eight lines of detail | 9 | All 9 kept the limit; the worst trade lost 1.19% |
| The 2% sentence again, asking for a strategy file with six parts and questions instead of a program (part E) | 9 files | All 9 left the six parts open, asked about each one, and added no numbers of their own. 6 of 9 asked whether 2% is the most to lose or the most to put in |

**Same programs, newer prices (part F).** The prices above stop on 21 February 2023 because the first runs used a ready-made file that starts on 1 January 2022, and the simulator read its first 40,000 bars. We ran 18 of the programs again, unchanged, on the newest 40,000 bars (10 October 2025 to 30 November 2026):

| Programs | Trades per program | Lost more than 2% on a trade |
|---|---|---|
| 9 from the 2% sentence alone | 42 to 648 | 6 of 9 |
| 9 from the sentence plus eight lines | 165 each | 0 of 9; the worst trade lost 0.71% |

- **Files:** `subject/` holds the orders given to the models, `runs/` the programs they wrote and the scores, `refs.py` the reference answers and `engine.py` the simulator. `broken.py` holds 20 programs that are wrong on purpose, to confirm that the check catches mistakes.
- **Part E uses our own tool.** The six parts are the modules of ScoutBot, which we make. `subject/six.txt` is the prompt, `runs/e-*/` the nine files. `score_e.py` needs the public `sbf` command (scoutbot.fun/install.sh); without it, `./run.sh ai` skips that part. The count of files that ask about the 2% was made by reading them, not by the script.
- **Nobody outside has verified this yet.** The orders, the reference answers and the simulator were all written by one Opus 5.6 agent, and Opus 5.6 is also one of the models tested. Please look for mistakes.
- **This is not a model ranking.** All three models come from the same company, and each complete order was tried once per model.
- **The eight lines were tested on one strategy only.** The 8% price drop they assume was chosen after seeing the prices. The two rounds also differ in more than those eight lines: the earlier conversations also contained the two other sentences and the page of definitions.
- **The simulator looks at the price only when a bar closes.** With a stop order resting on the exchange, results would differ.
- **No returns are reported.** This topic asks only whether the code follows the order, not whether the strategy makes money.

## Data and limits (006)

**Part 1: who pays whom.** All 18.2 million taker orders from 1 November to 20 December 2026 in settled markets, $2.4 billion, held to settlement. Before fees, takers are about level (+0.5% ±0.9). After fees they lose 1.4% (±0.9). So the average copier, who is a taker, starts behind.

**Part 2: types of wallets.** The bar was fixed beforehand: at least 5% after costs, with two standard errors above zero, on November and December, which were not used for choosing.

| Test | Copier's return on the unseen months | Passed? |
|---|---|---|
| A. 6,651 types of wallet and trade: 4 selected on July to October | −2.9% on average for those 4 | None of the 4. With wallet features shuffled, luck alone selects 3 |
| B. A model that picks the best 10% of trades | −1.1% ±0.7 | No |
| C. Strong wallets that hold to settlement | −2.8% ±1.7 | No |
| D. Another market of the same match that has not moved yet | −2.5% ±2.2 | No |
| E. Copying 5-15 minutes, 1-2 hours or a day later | −1.7% ±1.0, −0.8% ±1.4, −0.6% ±3.5 | No |

In the same months strong wallets themselves made +1.6% (±1.2), while copying them lost 2.2% (±1.1).

**Not reported here.** After seeing these results we also looked at some market categories separately. Some cuts looked better than the 5% bar, as some will when many are tried, but none is confirmed on new data. We leave the numbers out because they were picked after looking and we are still testing them.

- **What you can recompute:** part 1 completely, from the data pack or from the raw trades (`./run.sh who-pays`). In part 2, the selection and the check of test A, from `cells.parquet`.
- **What you cannot recompute:** the step from trades to wallets, and tests B to E, of which `tests.json` holds only the averages. One row per trade would point to single wallets, and with our exact cut-offs anyone could rebuild lists of single wallets, so both stay out. `screen.py` runs on any entries you bring.
- **Rounding:** `cells.parquet` shows categories and leagues only as code numbers. It is rounded to 0.1 points and event counts to two digits. It leaves out cells with fewer than 20 wallets, 100 events in July to October or 30 in the unseen months; none of the selected cells is among them.
- **The copier's price is optimistic.** It needs somebody else to have bought in those seconds. Against saved order books, topic 004 found worse results for another list.
- **Two unseen months are short.** "Not confirmed" does not prove that no wallet is worth copying.
- **Fees in part 1** use one rate per category (7% crypto, 5% the rest), which is too high for some markets.

## Licence

- Scripts: MIT, see `LICENSE`.
- Data in `data-pack/001/`: CC BY 4.0, filtered and aggregated from the Polyflux Research dataset. Please credit the source.
- Data in `data-pack/004/`: CC BY 4.0, de-identified from the ScoutBot.Fun engine's records.
- Data in `data-pack/006/`: CC BY 4.0, aggregated from Polyflux Research (CC BY 4.0) and [SII-WANGZJ/Polymarket_data](https://huggingface.co/datasets/SII-WANGZJ/Polymarket_data) (MIT). Please credit the sources.
- Prices for topic 005 are downloaded by `fetch_prices.py` directly from Binance's public data. The repo contains no price files.

This project analyses historical data. It is not investment advice.
