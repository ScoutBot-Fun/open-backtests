"""Turn entries.parquet into results.json: every published number comes from that file."""
import argparse
import json
import pathlib

import duckdb
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).parent


def boot(groups, values, arm, n, seed=1):
    """Mean of each arm and difference to the first arm, resampling whole events.

    Returns {arm: (mean, lo, hi)}, {arm: (diff, lo, hi)}.
    """
    arms = sorted(set(arm))
    code, _ = pd.factorize(groups)
    k = code.max() + 1
    s = np.stack([np.bincount(code[arm == a], values[arm == a], k) for a in arms])
    c = np.stack([np.bincount(code[arm == a], minlength=k) for a in arms]).astype(float)
    rng = np.random.default_rng(seed)
    draws = np.empty((n, len(arms)))
    for i in range(n):
        w = np.bincount(rng.integers(0, k, k), minlength=k)
        with np.errstate(invalid="ignore"):
            draws[i] = (s @ w) / (c @ w)
    est = s.sum(1) / c.sum(1)
    q = lambda x: [float(v) for v in np.nanpercentile(x, [2.5, 97.5])]
    return ({a: [float(est[i]), *q(draws[:, i])] for i, a in enumerate(arms)},
            {a: [float(est[i] - est[0]), *q(draws[:, i] - draws[:, 0])] for i, a in enumerate(arms) if i})


def summary(df, n):
    means, diffs = boot(df.grp.to_numpy(), df.ret.to_numpy(), df.level.to_numpy(), n)
    counts = df.groupby("level").agg(n=("ret", "size"), events=("grp", "nunique"), price=("price", "mean"),
                                     win=("payout", "mean"))
    return {str(l): {"ret": means[l], "diff": diffs.get(l), **{k: float(v) for k, v in counts.loc[l].items()}}
            for l in means}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=pathlib.Path, required=True)
    out = p.parse_args().out
    cfg = json.loads((HERE / "config.json").read_text())
    e = duckdb.execute(f"select * from '{out}/entries.parquet'").df()
    e["key"] = e.fold + e.slug + e.outcome.astype(str)
    n = cfg["bootstrap"]
    main_ = (e.list == "smart") & (e.window_h == cfg["window_hours"])
    ok = e.price.between(cfg["price_min"], cfg["price_max"]) & e.payout.notna()
    s = e[main_ & ok]
    r = {"levels": summary(s, n)}
    r["primary"] = r["levels"]["3"]["diff"]
    r["window_1h"] = summary(e[(e.list == "smart") & (e.window_h == 1) & ok], n)

    r["linked"] = {"levels": summary(e[(e.list == "smart_linked") & ok], n)}
    ow = duckdb.execute(f"select fold, owner, count(*) c from '{out}/owners.parquet' group by all").df()
    r["linked"]["wallets"] = int(ow.c.sum())
    r["linked"]["in_groups"] = int(ow[ow.c > 1].c.sum())
    r["linked"]["groups"] = int((ow.c > 1).sum())
    cnt = lambda name: int(((e.list == name) & (e.window_h == cfg["window_hours"]) & (e.level == 3)).sum())
    r["linked"]["third_signals"], r["linked"]["third_signals_wallets"] = cnt("smart_linked"), cnt("smart")

    m = e[main_]
    r["coverage"] = {str(l): {"signals": len(g), "no_fill": float(g.price.isna().mean()),
                              "outside_price": float((g.price.notna() & ~g.price.between(cfg["price_min"], cfg["price_max"])).mean()),
                              "unsettled": float(g.payout.isna().mean())} for l, g in m.groupby("level")}

    pl = e[e.list.str.startswith("random") & ok].groupby(["list", "level"]).ret.agg(["mean", "size"]).reset_index()
    r["random"] = {str(l): {"mean": float(g["mean"].mean()), "lo": float(g["mean"].min()), "hi": float(g["mean"].max()),
                            "n": float(g["size"].mean())} for l, g in pl.groupby("level")}

    w = s.pivot_table(index="key", columns="level", values="price")
    both = w[[1, 3]].dropna()
    first = s[(s.level == 1) & s.key.isin(both.index)]
    third = s[(s.level == 3) & s.key.isin(both.index)]
    r["waiting"] = {"n": len(both), "price_first": float(both[1].mean()), "price_third": float(both[3].mean()),
                    "median_rise": float((both[3] / both[1] - 1).median()),
                    "share_higher": float((both[3] > both[1]).mean()),
                    "ret_first": float(first.ret.mean()), "ret_third": float(third.ret.mean())}

    s = s.assign(bucket=pd.cut(s.price, [0, .2, .4, .6, .8, 1], labels=["0.05-0.2", "0.2-0.4", "0.4-0.6", "0.6-0.8", "0.8-0.95"]).astype(str))
    r["by"] = {}
    for col in ("fold", "category", "timing", "bucket"):
        r["by"][col] = {str(v): summary(g, 2000) for v, g in s.groupby(col) if (g.level == 3).sum() >= 30}
    t = s[s.level == 3]
    r["opposed"] = {str(k): {"n": len(g), "ret": boot(g.grp.to_numpy(), g.ret.to_numpy(), g.level.to_numpy(), 2000)[0][3]}
                    for k, g in t.groupby("opposed")}

    wl = duckdb.execute(f"select fold, count(*) eligible, count(rk) smart, median(t) filter (where rk is not null) med_t from '{out}/wallets.parquet' group by 1 order by 1").df()
    r["wallets"] = wl.to_dict("records")
    (out / "results.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps({k: r[k] for k in ("primary", "levels", "linked", "random", "waiting", "coverage", "opposed", "wallets")}, indent=1))
    for col, d in r["by"].items():
        for v, x in d.items():
            print(col, v, {l: (int(y["n"]), [round(100 * q, 1) for q in y["ret"]], y["diff"] and [round(100 * q, 1) for q in y["diff"]]) for l, y in x.items()})


if __name__ == "__main__":
    main()
