"""Hand-computed example: python -m pytest topics/001-smart-money-consensus/test_study.py"""
import json
import pathlib
import subprocess
import sys

import duckdb
import pytest

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import study  # noqa: E402

JUN, JUL = study.epoch("2026-06-02"), study.epoch("2026-07-02")


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    d = tmp_path_factory.mktemp("d")
    (d / "fills").mkdir(), (d / "settled").mkdir()
    con = duckdb.connect()
    con.execute("""create table t (token ubigint, market ubigint, outcome tinyint, payout double, slug varchar,
      event_slug varchar, event_title varchar, question varchar, created_at timestamp, end_date timestamp)""")
    con.execute("create table f (ts bigint, block_number bigint, log_index bigint, wallet ubigint, market ubigint,"
                " outcome tinyint, is_buy boolean, is_taker boolean, size double, price double)")

    def market(m, created, pays=(1.0, 0.0), slug=None):
        for o in (0, 1):
            con.execute("insert into t values (?,?,?,?,?,?,'','',?::timestamp,?::timestamp)",
                        [m * 10 + o, m, o, pays[o], slug or f"event-{m}", f"event-{m}", created, "2026-07-02 01:00:00"])

    def fill(ts, w, m, o, buy, size, price, taker=True):
        con.execute("insert into f values (?,1,1,?,?,?,?,?,?,?)", [ts, w, m, o, buy, taker, size, price])

    # 40 settled June markets. Wallets 1-3 win on 38 of 40, wallet 4 loses on all, wallet 5 is two-sided.
    for m in range(1, 41):
        market(m, "2026-06-01 00:00:00")
        for w in (1, 2, 3):
            fill(JUN + m, w, m, 0 if m > 2 else 1, True, 1000, 0.5)
        fill(JUN + m, 4, m, 1, True, 1000, 0.5)
        fill(JUN + m, 5, m, 0, True, 1000, 0.4)
        fill(JUN + m, 5, m, 1, True, 1000, 0.4)
    # July market 100: wallets 1, 2, 3 buy YES an hour apart; wallet 1 needs two buys to reach $100.
    market(100, "2026-07-01 00:00:00", slug="aaa-bbb-ccc-2026-07-02")
    fill(JUL, 1, 100, 0, True, 100, 0.5)
    fill(JUL + 60, 1, 100, 0, True, 120, 0.5)
    fill(JUL + 3600, 2, 100, 0, True, 1000, 0.6)
    fill(JUL + 7200, 3, 100, 0, True, 1000, 0.7)
    # Followers' prices. Too early, own fill, maker side and sells must not count.
    fill(JUL + 62, 9, 100, 0, True, 10, 0.99)
    fill(JUL + 70, 1, 100, 0, True, 10, 0.99)
    fill(JUL + 80, 9, 100, 0, True, 10, 0.99, taker=False)
    fill(JUL + 90, 9, 100, 0, True, 10, 0.50)
    fill(JUL + 91, 9, 100, 0, True, 30, 0.54)
    fill(JUL + 92, 9, 100, 0, False, 10, 0.10)
    fill(JUL + 7300, 9, 100, 0, True, 10, 0.80)
    # July market 101: a third buyer 25 hours after the first two never makes three within 24 hours.
    market(101, "2026-07-01 00:00:00")
    fill(JUL, 1, 101, 0, True, 1000, 0.5)
    fill(JUL + 10, 2, 101, 0, True, 1000, 0.5)
    fill(JUL + 25 * 3600, 3, 101, 0, True, 1000, 0.5)

    con.execute(f"copy t to '{d}/tokens.parquet'")
    con.execute(f"copy (select * from f where ts < {study.epoch('2026-07-01')}) to '{d}/fills/2026-06-02.parquet'")
    con.execute(f"copy (select * from f where ts between {JUL} and {JUL + 86399}) to '{d}/fills/2026-07-02.parquet'")
    con.execute(f"copy (select * from f where ts >= {JUL + 86400}) to '{d}/fills/2026-07-03.parquet'")
    con.execute(f"copy (select distinct market, case when market <= 40 then {JUN + 86400} else {JUL + 10800} end settled_ts from t) to '{d}/settled/x.parquet'")
    study_dir = d / "topic" / "x"
    study_dir.mkdir(parents=True)
    out = d / "out"
    subprocess.run([sys.executable, HERE / "study.py", "--data", d, "--out", out], check=True)
    return out


def rows(out, sql):
    return duckdb.connect().execute(sql.format(e=f"'{out}/entries.parquet'", w=f"'{out}/wallets.parquet'")).fetchall()


def test_wallet_list(result):
    got = dict(rows(result, "select wallet, rk is not null from {w} where fold = '2026-07-01'"))
    assert got == {1: True, 2: True, 3: True, 4: False}  # 5 is dropped as two-sided
    # wallet 1: 38 wins of $500, 2 losses of $500
    assert rows(result, "select pnl from {w} where fold = '2026-07-01' and wallet = 1")[0][0] == pytest.approx(18000)


def test_levels_and_times(result):
    got = rows(result, "select level, ts - %d from {e} where list = 'smart' and window_h = 24 and slug like 'aaa%%' order by 1" % JUL)
    assert got == [(1, 60), (2, 3600), (3, 7200)]
    assert rows(result, "select max(level) from {e} where list = 'smart' and slug = 'event-101'") == [(2,)]


def test_price_fee_and_return(result):
    p, r, timing = rows(result, "select price, ret, timing from {e} where list = 'smart' and window_h = 24 and slug like 'aaa%' and level = 1")[0]
    assert p == pytest.approx(0.53)  # (10*0.50 + 30*0.54) / 40
    assert r == pytest.approx(1 / 0.53 - 1 - 0.05 * 0.47)
    assert timing == "before"  # kickoff 01:00, signal 00:01
    assert rows(result, "select price from {e} where list = 'smart' and window_h = 24 and slug like 'aaa%' and level = 2") == [(None,)]
    assert rows(result, "select timing from {e} where list = 'smart' and window_h = 24 and slug like 'aaa%' and level = 3") == [("in_play",)]
