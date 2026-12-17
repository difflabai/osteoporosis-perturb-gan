"""Score condition averages once per source ID without selecting genes by significance."""

import argparse

import h5py
import numpy as np
import pandas as pd
from scipy.special import ndtri
from scipy.stats import rankdata

from common import DATA, HERE, OLD, ROOT, N, hashes, read, registry, save

H5 = "deseq2.h5ad"
FULL = "4c9d51eed3e60ea8132224dcf2460df675a29dd32194c50b9d7cb039c2ea7636"
AXES = ["direct", "separate", "external", "rank", "signed", "copd", "bone", "alz"]


def axes():
    a = read(ROOT / "repurpose/contrasts.csv.gz").set_index("gene")
    other = read(ROOT / "specificity/patterns.csv.gz").set_index("gene")
    for name, site in zip(
        ["copd", "bone", "alz"], ["copd", "osteo", "alz"], strict=True
    ):
        a[name] = other["direct_" + site].reindex(a.index)
    if (
        not a.index.is_unique
        or len(a) != 978
        or not a.direct.dropna().index.equals(a.separate.dropna().index)
    ):
        raise ValueError("Bad gene list")
    return a


def select(part):
    if part == "listed":
        from shortlist import verify

        verify()
    elif part != "development":
        raise ValueError("Unknown split")
    roster = registry()
    allowed = ["development"] if part == "development" else ["listed", "no features"]
    return roster[roster.role.isin(allowed)].sort_values("CID").reset_index(drop=True)


def unpack(part):
    x = select(part)
    hashes({H5: FULL})
    with h5py.File(DATA / H5, "r") as h:
        raw = pd.Index(h["obs/_index"].asstr()[:])
        if not raw.str.fullmatch(r"[0-9]+::THP-1::24h::10000\.0").all():
            raise ValueError("Not the registered exposure")
        ids = raw.str.split("::").str[0].astype(int)
        genes = pd.Index(h["var/_index"].asstr()[:])
        a = axes()
        if (
            not ids.is_unique
            or not genes.is_unique
            or len(ids) != N
            or set(ids) != set(registry().CID)
            or len(genes) != 19161
        ):
            raise ValueError("Identifiers changed")
        rows = ids.get_indexer(x.CID)
        a = a[a.index.isin(genes)]
        cols = genes.get_indexer(a.index)
        if (
            len(a) != 961
            or len(a.direct.dropna()) != 958
            or np.min(cols) < 0
            or np.min(rows) < 0
        ):
            raise ValueError("Changed alignment")

        def matrix(name):
            obj = h["layers/" + name]
            if obj.shape != (len(ids), len(genes)):
                raise ValueError("Wrong orientation")
            # Read only rows of the requested study split.
            return np.stack([obj[i, :][cols] for i in rows])

        m = matrix("logFC")
        p = matrix("pValue")
        if not np.all((p[np.isfinite(p)] >= 0) & (p[np.isfinite(p)] <= 1)):
            raise ValueError("Invalid probability")
    return x, a, m, p


def opposition(y, axis, ranks=False):
    v = np.asarray(y, dtype=float)
    u = np.broadcast_to(np.asarray(axis, dtype=float), v.shape)
    ok = np.isfinite(v) & np.isfinite(u)
    count = ok.sum(axis=1)

    def norm(a):
        if ranks:
            a = rankdata(np.where(ok, a, np.nan), axis=1, nan_policy="omit")
        avg = np.where(ok, a, 0.0).sum(axis=1) / np.maximum(count, 1)
        return np.where(ok, a - avg[:, None], 0.0)

    a, b = norm(v), norm(u)
    num = (a * b).sum(axis=1)
    den = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    return np.divide(-num, den, out=np.full(len(v), np.nan), where=den > 0), count


def score(x, a, m, p):
    x = x.copy()
    for col in AXES:
        v = a["direct" if col in ("signed", "rank") else col].to_numpy()
        values = (
            m if col != "signed" else -np.sign(m) * ndtri(np.clip(p / 2, 5e-101, 0.5))
        )
        raw, n = opposition(values, v, col == "rank")
        total = int(np.isfinite(v).sum())
        if total < 800:
            raise ValueError("Small intersection")
        x[col] = np.where(10 * n >= 9 * total, raw, np.nan)
        x[col + "_genes"] = n
        if col == "direct":
            x["genes"] = n
            x["partial"] = raw
    x["eligible"] = x.direct.notna()
    return x


def drug_scores(t):
    s = t.groupby("key", sort=True)
    agg = s.agg(
        name=("name", "first"),
        role=("role", "first"),
        family=("family", "first"),
        group=("group", "first"),
        fold=("fold", "first"),
        ids=("CID", "size"),
        metadata=("metadata", "sum"),
        eligible=("eligible", "sum"),
        fewest=("genes", "min"),
        most=("genes", "max"),
        low=("direct", "min"),
        high=("direct", "max"),
    )
    sufficient = t[t.eligible]
    return agg.join(sufficient.groupby("key")[AXES].mean()).reset_index()


def calibration(dev):
    if set(dev.role) != {"development"} or dev.fold.min() < 0:
        raise ValueError("Unexpected calibration rows")
    z = dev[AXES]
    if z.count().min() < 200 or z.std(ddof=0).min() <= 0:
        raise ValueError("Small development set")
    return (
        pd.DataFrame(
            {
                "n": z.count(),
                "mean": z.mean(),
                "sd": z.std(ddof=0),
                "cut": z.quantile(0.9).clip(lower=0.05),
            }
        )
        .rename_axis("axis")
        .reset_index()
    )


def apply(t, cal):
    c = cal.set_index("axis")
    z = t.copy()
    cut = c.loc["direct", "cut"]

    def call(name, thr):
        return z[name].gt(thr).astype(int).where(z[name].notna())

    z["hit"] = call("direct", cut)
    z["original_cut"] = call("direct", OLD)
    z["generated"] = call("separate", cut)
    z["other_bone"] = call("external", 0.05)
    z["above_both"] = z.low.gt(cut).where(z.low.notna())
    for j in ["rank", "signed", "bone"]:
        z[j + "_hit"] = call(j, c.loc[j, "cut"])
    v = ["bone", "copd", "alz"]
    adj = (z[v] - c.loc[v, "mean"]) / c.loc[v, "sd"]
    z["margin"] = adj.bone - adj[["copd", "alz"]].max(axis=1, skipna=False)
    z["closer"] = z.margin.gt(0).where(z.margin.notna())
    return z


def main(part, check):
    x, a, m, p = unpack(part)
    raw = score(x, a, m, p)
    save(part + "_ids.csv", raw, check)
    agg = drug_scores(raw)
    if part == "development":
        cal = calibration(agg)
        save("thresholds.csv", cal, check)
    cal = read(HERE / "thresholds.csv")
    full = apply(agg, cal)
    save(part + ".csv", full, check)
    print(full.groupby("group").hit.agg(["size", "count", "sum"]).to_string())
    if part == "development":
        print(cal[["axis", "n", "cut"]].to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("part", choices=["development", "listed"])
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    main(args.part, args.check)
