# 005 事前登記：AI 寫的交易程式，會照指令做嗎？

這份計畫是英文原文。它先寫在不公開的 repo，2026-12-30 才放進來，所以這裡的 git 時間不能證明計畫寫在結果之前。A、B 兩部分寫於 2026-12-24，C 是看過 A、B 之後加的，D 是 2026-12-25 加的，加的理由都寫在下面。

E、F 兩部分（2026-12-31、2027-01-01）是 2027-01-01 補進來的，一樣先寫在不公開的 repo。Parts E and F were added here on 2027-01-01; like the rest, their plans were first written in a private repo, so the git dates here prove nothing.

## Plan, written before any model was asked (2026-12-24)

**Question.** When a new model turns a plain-words order into a strategy, does the code do what the order says? If not, at which step does it go wrong?

**Part A, exact orders.** 20 orders (`subject/orders.json`), each with a hand-written reference (`refs.py`). Three models, one attempt each: Claude Opus 5.6, Sonnet 5.6, Haiku 5.5. Five orders per session.
**Part B, loose orders.** 3 sentences of the kind people really type (`subject/loose.json`). Same models, three fresh sessions each: 27 programs. There is no right answer; we count how different the programs are and whether the stated loss limit holds.

**Conditions.** Subagents of Claude Code with default settings, asked to write the file in one go without running it. Not the raw API. The session's reasoning effort applies to all three. This is not a ranking of models: one attempt per order is too few for that.

**Scoring A.** Same prices (BTCUSDT 15 min, 2022-01-01 to 2023-02-21, 40,000 bars), same simulator. Same position wanted on every bar = "same". Anything else is read by hand from the first bar that differs, and put down to (a) the model, (b) an order that can be read two ways, (c) our reference. (b) and (c) are published, not counted against the model. If (c), the reference is fixed and all programs are scored again.
**Checker controls.** Every reference against itself (must be 100%), and one deliberately broken version per order (must differ).
**Scoring B.** Number of trades, share of time in the market, and per limit: B1 trades that lost more than 2% of the account; B2 trades opened on a day already down 3%, and days that ended more than 3% down.
**Never reported:** returns, win rates, or which program "made money".
**Not decided by the result:** the piece is published also if every program is right.

### Addendum, written after parts A and B were scored and before part C was run

Part A came back 60 of 60 identical to the reference. Part B did not hold its limits. That suggests the gap is in the wording, not in the coding, but part A and part B differ in more than one way, so it is only a guess.
**Part C** tests it: the same 20 orders, word for word, the same three models, but the page of house conventions is removed from the rules (`subject/RULES-no-conventions.md`). Everything else stays. Scored against the same references. Expected: orders that lean on a definition (RSI, ATR, "the previous N bars", what "down 3%" is measured from) change; the others do not. A program that differs here is not "wrong"; it filled a gap in its own way. The number published is how many of 60 came out different from what the full page produced.

### Addendum 2, 2026-12-25, written before part D was run

For the second version of the essay I checked its advice before repeating it. `margin.py` runs one plain breakout rule in 9 settings (three lookbacks, three stop distances). Planning to lose 1% at the stop kept every trade under 2% in only 1 of the 9. The first version of the essay said the two programs that held the limit "planned for about 1%". That is true of those two programs and wrong as advice. A cap on position size kept all 9: with at most 25% of the account in one trade, the worst was 1.42%.

**Part D** tests the page itself. Same loose sentence as B1, plus eight answers (`subject/filled.json`). Same three models, three fresh sessions each, 9 programs, no conventions page, not run by the model. Counted: trades, trades that lost over 2%, worst trade, distinct behaviours (B1 had 8 of 9), and the choices each reply lists under line 8.
Expected: no trade over 2%, because 25% times the worst fall in this data (about 6% inside one bar) is under 2%, and far fewer distinct behaviours. Published whatever the result. The cap comes from 2% / 8%, not from trying values, but I had seen the price data when I chose 8%.

### Addendum 3, 2026-12-31, written before part E was run

The essay should make one point: a trading order has six parts (the six modules ScoutBot uses), and the reader should leave with one thing to do. So the thing to do has to be tested first.
**Part E.** The same loose sentence as B1, given with the prompt the essay would print (`subject/six.txt`) and the public `sbf` 0.2.7 command line, signed out. Same three models, three fresh sessions each: 9 strategy files in `runs/e-<model>/<n>.strategy.md`.
**Counted per file:** modules marked open (0 to 6), whether each open module carries a question, numbers in filled modules that the sentence never gave (anything except 2%), and what `sbf strategy validate` says. The sentence leaves something unsaid in all six modules, so six open modules is the best possible answer.
**Expected:** most modules open, no run where the file is accepted as ready to run. If the models fill blanks with their own numbers anyway, the essay says so and the prompt is not offered as a fix. Published whatever the result. Our own product is being tested by us; the essay says that too.

### Addendum 4, 2027-01-01, written before part F was run

The essay needs a note on why the prices stop at 21 February 2023. The real reason is not a choice of market: the first runs used the ready-made price file of a public benchmark (MintEval), which starts on 1 January 2022, and the simulator read its first 40,000 bars.
**Part F** checks whether the result hangs on that stretch. The nine B1 programs and the nine part D programs, unchanged, on the last 40,000 bars Binance has published as monthly files. Counted: trades, trades that lost over 2%, worst trade. One stretch, run once, published whatever the result.
