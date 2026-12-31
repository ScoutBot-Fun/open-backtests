"""Hand-computed examples: python -m pytest topics/006-which-wallets-are-worth-copying"""
import importlib.util
import pathlib
import sys

import duckdb
import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


screen = load("screen")
who = load("who_pays")
wt_analyze_spec = importlib.util.spec_from_file_location("wallet_types_analyze", HERE / "analyze.py")
analyze = importlib.util.module_from_spec(wt_analyze_spec)
wt_analyze_spec.loader.exec_module(analyze)


def test_who_pays_by_hand(tmp_path):
    (tmp_path / "fills").mkdir()
    con = duckdb.connect()
    con.execute("create table m (mid varchar, market ubigint, slug varchar, event_slug varchar, event_title varchar, question varchar, closed int, outcome_prices varchar)")
    con.execute("insert into m values ('1', 1, 'who-wins', 'vote', '', '', 1, '[''1'', ''0'']'), ('2', 2, 'open-one', 'open', '', '', 0, '[''0.4'', ''0.6'']')")
    con.execute(f"copy m to '{tmp_path}/markets.parquet' (format parquet)")
    con.execute("create table f (ts bigint, wallet ubigint, market ubigint, outcome tinyint, is_buy boolean, is_taker boolean, size double, price double)")
    con.execute("""insert into f values
      (10, 7, 1, 0, true, true, 100, 0.40),   -- buys 100 winners for 40: +60
      (10, 8, 1, 0, false, false, 100, 0.40), -- the maker on the other side: not counted again
      (20, 9, 1, 0, false, true, 50, 0.60),   -- sells the winner at .60 = buys the loser at .40 for 20: -20
      (30, 7, 2, 0, true, true, 10, 0.40)     -- not settled""")
    con.execute(f"copy f to '{tmp_path}/fills/2026-11-01.parquet' (format parquet)")
    who.orders(con, tmp_path, "2026-11-01", "2026-11-01")
    r = who.sums(con)
    a = r[r.split == "all"].iloc[0]
    assert (a.orders, a.pnl, a.taker_usd, a.maker_usd) == (2, 40, 60, 90)
    assert a.fee == pytest.approx(.05 * .24 * 150)
    v = analyze.who_pays(r)["all"]["all"]
    assert v["taker"][0] == pytest.approx(40 / 60) and v["maker"][0] == pytest.approx(-40 / 90)
    assert not set(r) & {"event", "market", "wallet"}


def entries():
    rows = []
    for fold in range(6):
        for w in range(10):
            for e in range(8):
                rows.append(dict(fold=fold, wallet=w, market=fold * 100 + e, outcome=0, event=f"{fold}-{e}", ts=fold * 1000 + w * 10 + e,
                                 net=.10 if w >= 8 else -.02, **{f: w for f in screen.WALLET}, **{f: 0 for f in screen.SIGNAL}))
    return pd.DataFrame(rows)


def test_cell_counts_a_market_side_once_and_takes_the_first_signal():
    d = entries()
    c = screen.cells(d, screen.codes(d))
    top = c[(c.a == "own") & (c.b == "") & (c.a_bin == 4)].iloc[0]       # wallets 8 and 9
    assert (top.events, top.events_unseen, top.months_up) == (32, 16, 4) # 8 events a month, not 16
    assert top.ret == pytest.approx(.10) and top.se == pytest.approx(0)
    everyone = c[(c.a == "cat") & (c.b == "")].iloc[0]                   # wallet 0 comes first in every market
    assert everyone.ret == pytest.approx(-.02)


def test_standard_error_by_hand():
    d = entries().iloc[[0, 1]].assign(net=[.3, .1])
    c = screen.cells(d, {"cat": np.zeros(2, int)})
    assert c.ret[0] == pytest.approx(.2)
    assert c.se[0] == pytest.approx(np.sqrt(.1 ** 2 + .1 ** 2) / 2)


def test_selection_rule():
    c = pd.DataFrame(dict(events=[300, 299, 300, 300], ret=[.05, .05, .049, .05], se=[.02, .02, .02, .025], months_up=3,
                          events_unseen=30, ret_unseen=.05, se_unseen=[.02, .02, .02, .02]))
    assert screen.selected(c).tolist() == [True, False, False, False]
    assert screen.confirmed(c).tolist() == [True, False, False, False]
