"""Test A: does any type of wallet or signal make copying pay? Every single feature and every pair of features.

    python topics/006-which-wallets-are-worth-copying/screen.py --entries entries.parquet --out data/006

Bring your own entries: one row per copied signal, with
  fold      0-3 = the months used for choosing, 4-5 = the months kept unseen
  wallet, market, outcome, event, ts
  net       return of the copier, per dollar, after all costs
  features  WALLET ones describe the wallet before the month began and are cut into five equal groups per month,
            SIGNAL ones must already be small integers (-1 = leave out)
Our own entries are not in the data pack, because they would point to single wallets. cells.parquet is what this
script wrote for them, rounded.
"""
import argparse
import itertools
import pathlib

import numpy as np
import pandas as pd

WALLET = ["own", "own_t", "fol", "fol_t", "h_lp", "ev", "lg_share", "usd", "mk", "sell", "mpd", "ndays", "hpd", "usd_mkt", "age"]
SIGNAL = ["cat", "lg", "price", "slip", "home"]
K = 30  # more than the number of values of any feature


def codes(d, shuffle=None):
    """Feature -> integer per row. With a seed, wallet features are dealt out again among the wallets of a month."""
    w = d.drop_duplicates(["fold", "wallet"])[["fold", "wallet", *WALLET]].reset_index(drop=True)
    b = pd.DataFrame({f: w.groupby("fold")[f].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False)) for f in WALLET})
    b = b.fillna(-1).astype(int)
    if shuffle is not None:
        rng, order = np.random.default_rng(shuffle), np.arange(len(w))
        for f in w.fold.unique():
            i = np.flatnonzero(w.fold == f)
            order[i] = rng.permutation(i)
        b = b.iloc[order].reset_index(drop=True)
    b[["fold", "wallet"]] = w[["fold", "wallet"]]
    m = d[["fold", "wallet"]].merge(b, on=["fold", "wallet"], how="left")
    return {f: m[f].to_numpy() for f in WALLET} | {f: d[f].to_numpy().astype(int) for f in SIGNAL}


def cells(d, feature):
    """Mean, standard error (whole events) and counts of every cell, for the choosing months and the unseen ones.

    d must be sorted by time. A market side counts once per month and cell: the first signal.
    """
    side = pd.factorize(pd.MultiIndex.from_frame(d[["fold", "market", "outcome"]]))[0].astype(np.int64)
    event, net, fold = pd.factorize(d.event)[0].astype(np.int64), d.net.to_numpy(), d.fold.to_numpy()
    n_ev, size, rows = event.max() + 1, K * K, []
    for a, b in [(f, None) for f in feature] + list(itertools.combinations(feature, 2)):
        x, y = feature[a], feature[b] if b else np.zeros(len(d), int)
        use = np.flatnonzero((x >= 0) & (y >= 0))
        cell = x[use] * K + y[use]
        first = np.unique(side[use] * size + cell, return_index=True)[1]
        use, cell = use[first], cell[first]
        out = {}
        for name, part in (("seen", fold[use] < 4), ("unseen", fold[use] >= 4)):
            i, c = use[part], cell[part]
            groups, inv = np.unique(c * n_ev + event[i], return_inverse=True)
            s, n, gc = np.bincount(inv, net[i]), np.bincount(inv), groups // n_ev
            bets = np.bincount(gc, n, size)
            mean = np.bincount(gc, s, size) / np.maximum(bets, 1)
            se = np.sqrt(np.bincount(gc, (s - mean[gc] * n) ** 2, size)) / np.maximum(bets, 1)
            out[name] = mean, se, np.bincount(gc, minlength=size)
        early = fold[use] < 4
        months = np.bincount(cell[early] * 4 + fold[use][early], net[use][early], size * 4).reshape(size, 4)
        for v in np.flatnonzero(out["seen"][2]):
            rows.append((a, v // K, b or "", v % K if b else -1, *(q[v] for q in out["seen"]), (months[v] > 0).sum(), *(q[v] for q in out["unseen"])))
    return pd.DataFrame(rows, columns=["a", "a_bin", "b", "b_bin", "ret", "se", "events", "months_up", "ret_unseen", "se_unseen", "events_unseen"])


def selected(c):
    """The rule fixed beforehand: enough events, 5% or more, two standard errors above zero, up in 3 of 4 months."""
    return (c.events >= 300) & (c.ret >= .05) & (c.ret - 2 * c.se > 0) & (c.months_up >= 3)


def confirmed(c):
    return selected(c) & (c.events_unseen >= 30) & (c.ret_unseen >= .05) & (c.ret_unseen - 2 * c.se_unseen > 0)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--entries", required=True)
    a.add_argument("--out", required=True)
    a = a.parse_args()
    d = pd.read_parquet(a.entries).sort_values(["ts", "wallet"]).reset_index(drop=True)
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    for name, seed in (("cells", None), ("cells-shuffled", 1)):
        c = cells(d, codes(d, seed))
        c.to_parquet(pathlib.Path(a.out) / f"{name}.parquet", index=False)
        print(f"{name}: {len(c)} cells, {selected(c).sum()} selected, {confirmed(c).sum()} confirmed")
