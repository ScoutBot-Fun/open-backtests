"""Data pack -> results.json, printed next to the numbers computed from the unrounded private export.

entries.parquet gives every average, events.parquet the 95% range of the primary test (whole events
resampled). The other ranges need the event of each row, which the pack leaves out on purpose, so
they come from counts.json ("exact") and cannot be recomputed here.
Returns are per equal-dollar entry, held to settlement, after Polymarket's own fee.
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd

TOOL_FEES = {"tool_fee_0.45%": .0045, "tool_fee_1%": .01}


def returns(price, payout, fee_rate, extra=0.0):
    return payout / price - 1 - fee_rate * (1 - price) - extra


def average(df, col="entry"):
    df = df[df[col].between(.05, .95)]
    return {"n": len(df), "ret": float(returns(df[col], df.payout, df.fee_rate).mean()),
            "price": float(df[col].mean()), "win": float(df.payout.mean())}


def primary_range(events, draws=5000, seed=1):
    g = np.column_stack([events.gross_sum - events.fee_sum, events.n]).astype(float)
    rng = np.random.default_rng(seed)
    b = np.array([g[rng.integers(0, len(g), len(g))].sum(0) for _ in range(draws)])
    return [float(v) for v in np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])]


def study(e, events):
    can, cannot = e[e.over == "0"], e[e.over != "0"]
    res = {"primary": average(can), "chase_1c": average(e[e.over.isin(["0", "1"])]),
           "chase_3c": average(e[e.over.isin(["0", "1", "3"])]), "no_cap": average(e[e.over != "none"]),
           "leader_all": average(e, "leader_price"), "leader_we_could_buy": average(can, "leader_price"),
           "leader_we_could_not": average(cannot, "leader_price"),
           "within_3s": average(can[can.within_3s]), "over_3s": average(can[~can.within_3s]),
           "sport": average(can[can.sport]), "not_sport": average(can[~can.sport]),
           "without_updown": average(can[~can.updown])}
    res["primary"]["lo"], res["primary"]["hi"] = lo, hi = primary_range(events)
    res["primary"]["events"] = len(events)
    for name, fee in TOOL_FEES.items():
        res["primary"][name] = [res["primary"]["ret"] - fee, lo - fee, hi - fee]
    return res


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--out", required=True)
    out = pathlib.Path(a.parse_args().out)
    counts = json.loads((out / "counts.json").read_text())
    res = study(pd.read_parquet(out / "entries.parquet"), pd.read_parquet(out / "events.parquet"))
    (out / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"{'':22}{'data pack':>10}   from the private export")
    for k, v in res.items():
        x = counts["exact"][k]
        print(f"{k:22}{v['ret']:>+10.1%}   {x['ret']:+.1%} ({x['lo']:+.1%} to {x['hi']:+.1%}) n={x['n']} events={x['events']}")
    x = counts["exact"]["primary_all_days"]
    print(f"{'primary, all days':22}{'':10}   {x['ret']:+.1%} ({x['lo']:+.1%} to {x['hi']:+.1%}) n={x['n']} events={x['events']}")
    p = res["primary"]
    print(f"primary range from the data pack: {p['lo']:+.1%} to {p['hi']:+.1%}")
