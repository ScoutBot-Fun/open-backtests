"""Hand-computed examples: python -m pytest topics/004-copy-at-the-order-book"""
import gzip
import importlib.util
import json
import pathlib

import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(f"book_{name}", HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


study, analyze = load("study"), load("analyze")
T0 = 1797321600000  # 2026-12-15 16:00 Taipei


def test_walk_spends_ten_dollars_from_the_lowest_ask():
    # 10 shares at 0.40 = 4 dollars, then 6 dollars at 0.50 = 12 shares: 10 / 22 shares
    price = study.walk(np.array([[.4, .5], [.4, .5], [.4, np.nan]]), np.array([[10., 100.], [25., 0.], [10., np.nan]]))
    assert price[0] == pytest.approx(10 / 22)
    assert price[1] == pytest.approx(.4)
    assert np.isnan(price[2])  # only 4 dollars on offer


@pytest.fixture()
def x(tmp_path):
    def market(slug, tokens, pay, closed=True):
        return {"slug": slug, "event": slug, "outcomePrices": json.dumps(pay), "clobTokenIds": json.dumps(tokens),
                "closed": closed, "feesEnabled": True, "feeSchedule": {"rate": .05}, "sportsMarketType": None, "gameStartTime": None}
    (tmp_path / "m.json").write_text(json.dumps([
        market("a", ["1", "2"], ["1", "0"]), market("b", ["3", "4"], ["0", "1"]), market("c", ["5", "6"], ["0.4", "0.6"], False)]))
    sig = ["signal_id,leader,token_id,condition_id,side,leader_price,leader_notional_usd,block_time_ms,received_ms,decision_ms"]
    add = lambda i, tok, price, t, side="BUY": sig.append(f"s{i},w,{tok},c,{side},{price},50,{t},{t + 500},{t + 2500}")
    add(1, "1", .50, T0)                 # ask 0.48 -> we can enter
    add(2, "1", .60, T0 + 60000)         # second signal on the same side: ignored
    add(3, "3", .50, T0)                 # ask 0.52 -> two cents too dear
    add(4, "5", .50, T0)                 # not settled
    add(5, "4", .50, T0)                 # only an old book
    add(6, "2", .50, T0, "SELL")         # sells are ignored
    book = ["token_id,write_ms,bid1_price,bid1_size,bid_levels,ask_levels," + ",".join(f"ask{i}_price,ask{i}_size" for i in range(1, 6))]
    put = lambda tok, t, ask: book.append(f"{tok},{t},0.4,10,1,1,{ask},1000" + "," * 8)
    put("1", T0 + 2000, .48), put("1", T0 + 3000, .10)   # the second book is after our decision
    put("3", T0 + 2000, .52), put("5", T0 + 2000, .50), put("4", T0 - 60000, .40)
    for name, lines in (("x_signals_l-01", sig), ("x_books-01", book)):
        with gzip.open(tmp_path / f"{name}.csv.gz", "wt") as f:
            f.write("\n".join(lines) + "\n")
    return study.entries(study.first_signals(tmp_path, study.markets(tmp_path / "m.json"))).set_index("token_id")


def test_first_signal_last_book_before_decision(x):
    assert sorted(x.index) == ["1", "3", "4", "5"]
    assert x.entry["1"] == pytest.approx(.48) and x.over["1"] == "0"
    assert x.entry["3"] == pytest.approx(.52) and x.over["3"] == "3"
    assert np.isnan(x.entry["4"]) and x.over["4"] == "none"
    assert np.isnan(x.payout["5"])


def test_published_tables_hold_no_identifier(x):
    rows, events = study.publish(x.reset_index())
    assert set(rows) == {"leader_price", "entry", "over", "payout", "fee_rate", "sport", "updown", "within_3s"}
    assert set(events) == {"n", "gross_sum", "fee_sum"}
    assert len(rows) == 3 and len(events) == 1
    assert rows.leader_price.isna().all()  # fewer than RARE rows of this kind


def test_return_by_hand():
    # buy at 0.40, pays 1: 1/0.4 - 1 = 1.5, fee 0.05 * 0.6 = 0.03, tool fee 0.01
    assert analyze.returns(.4, 1, .05, .01) == pytest.approx(1.46)
    e = pd.DataFrame({"entry": [.4, .5, .97], "payout": [1., 0., 1.], "fee_rate": .05})
    assert analyze.average(e)["ret"] == pytest.approx((1.47 - 1.025) / 2)
