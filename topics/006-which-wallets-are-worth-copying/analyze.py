"""Data pack -> results.json. Ranges are two standard errors, with whole events resampled.

who_pays.parquet  sums per event, from public fills only: every figure below is recomputed here
cells.parquet     test A, rounded: the selection and the check on unseen months are redone here
tests.json        the other tests, already averaged: only printed, cannot be recomputed from the pack
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd

import screen


def who_pays(d, draws=500, seed=7):
    """Dollar-weighted return of takers before and after fees, and of the makers on the other side."""
    rng, out = np.random.default_rng(seed), {}
    for (split, part), g in d.groupby(["split", "part"]):
        v = g[["pnl", "fee", "taker_usd", "maker_usd"]].to_numpy()
        b = np.array([v[rng.integers(0, len(v), len(v))].sum(0) for _ in range(draws)])
        r = lambda x: {"taker": x[..., 0] / x[..., 2], "taker_after_fee": (x[..., 0] - x[..., 1]) / x[..., 2], "maker": -x[..., 0] / x[..., 3]}
        mean, spread = r(v.sum(0)), r(b)
        out.setdefault(split, {})[part] = {"orders": int(g.orders.sum()), "events": len(g), "usd": float(v[:, 2].sum())} | {
            k: [float(mean[k]), float(2 * spread[k].std())] for k in mean}
    return out


def cells(c):
    s = c[screen.selected(c)]
    return {"published_cells": len(c), "selected": len(s), "confirmed": int(screen.confirmed(c).sum()),
            "mean_unseen_return_of_selected": float(s.ret_unseen.mean())}


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--out", required=True)
    out = pathlib.Path(a.parse_args().out)
    res = {"who_pays": who_pays(pd.read_parquet(out / "who_pays.parquet")),
           "cells": cells(pd.read_parquet(out / "cells.parquet")),
           "cells_shuffled": cells(pd.read_parquet(out / "cells-shuffled.parquet")),
           "tests": json.loads((out / "tests.json").read_text())}
    (out / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for split, parts in res["who_pays"].items():
        for part, v in parts.items():
            print(f"{split:11}{part:16}" + "  ".join(f"{k} {v[k][0]:+.1%} ±{v[k][1]:.1%}" for k in ("taker", "taker_after_fee", "maker")))
    for k in ("cells", "cells_shuffled"):
        print(k, res[k])
    for t in res["tests"]:
        print(f"{t['test']:13}{t["what"]:80}{t['period']:9}{t['ret']:+.1f}% ±{t['two_se']:.1f}  about {t['events']:,} events")
