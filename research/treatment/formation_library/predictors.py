"""Predict a rise in ALP using prior measurements with all relatives withheld."""

import argparse
import sys

import numpy as np
import pandas as pd

from library import HERE, ROOT, ROUND, emit, read, stamp
from rna import PANEL, axes
from states import engine, features

sys.path.insert(0, str(ROOT / "wider_tests"))
from fit import blocks, ranked, ridge_blocks, training
from inputs import CG, COMPS, OBS, PRIME
from roster import chemistry, kernels

TITLE = "Recovering a published bone cell shortlist"
ENDPOINT = "On the eleven-entry shortlist in Table 1 after a mouse cell ALP screen at 10 µM. Unlisted entries have no individual effect label."


def joined(p, x):
    v = (
        pd.concat([p[["key", "smiles"]], x[["key", "smiles"]]])
        .drop_duplicates("key")
        .sort_values("key", ignore_index=True)
    )
    k, g = chemistry(v)
    take = pd.Index(v.key).get_indexer(list(p.key) + list(x.key))
    if min(take) < 0:
        raise ValueError("Missing link")
    return k[np.ix_(take, take)], np.array(g)[take]


def predict(p, x):
    chem, g = joined(p, x)
    tr = np.flatnonzero(~p.test.to_numpy())
    ix = np.arange(len(p), len(p) + len(x))
    y = np.vstack((training(p), np.full((len(x), 1), np.nan)))
    if len(tr) != 72 or not x.test.all() or not np.isnan(y[ix]).all():
        raise ValueError("Unexpected training set")
    m, h = blocks(chem, tr, ix, g, y)
    b = {"Training mean": m[:, 0], "Three neighbors": h[:, 0]}
    data = engine.features()
    alt = features()
    for name in ["Chemistry", *data]:
        if name == "Chemistry":
            mat = chem
            label = name
        else:
            v = np.vstack([data[name], alt[name]])
            mat = (chem + kernels.cosine(v)) / 2
            label = "CellGemma " + name
        b[label] = ridge_blocks(mat, tr, ix, g, y)[:, 0]
    a = x[["key", "previous", "training_parent"]].copy()
    a["family"] = g[ix]
    a["old_family"] = np.isin(g[ix], g[: len(p)])
    a["training_family"] = np.isin(g[ix], g[tr])
    a["withheld"] = a.family.map(pd.Series(g[tr]).value_counts()).fillna(0).astype(int)
    a["fit"] = len(tr) - a.withheld
    if not (a.loc[a.training_parent, "withheld"] > 0).all() or (a.fit < 3).any():
        raise ValueError("Family leakage")
    return pd.DataFrame(b, index=pd.Index(x.key)).round(12), a


def combine(t):
    z = t.copy()
    r = t.rank(method="average", pct=True)
    for name, other in [(PRIME, CG), (OBS, "CellGemma measured")]:
        z[name] = (0.5 * (r[PANEL] + r[other])).round(13)
    return z


def routine(x, base, signal):
    tables = []
    for label, mask in [
        ("full", x.primary),
        ("near", x.primary),
        ("exact level", x.primary),
        ("exact name", x.primary & x.exact),
        ("two sources", x.primary & x.two_sources),
        ("initial", x.first_pass),
        ("new parents", x.primary & ~x.previous),
        ("new families", x.primary & ~x.old_family),
        ("verified listings", x.verified),
    ]:
        a = base.loc[x.loc[mask, "key"]]
        if label != "full":
            pool = "exact" if label == "exact level" else "near"
            t = signal[signal.pool == pool].drop(columns="pool").set_index("key")
            a = combine(a.join(t, how="inner", validate="1:1"))
        if len(a) < 10:
            continue
        tables.append(ranked(x, a, label, 1.0))
    return pd.concat(tables, ignore_index=True)


def freeze(check=False):
    p = read("../wider_tests/compounds.csv", dtype={"code": str})
    x = read("compounds.csv")
    if not x.key.is_unique or not x.um.eq(10).all() or not p.um.eq(3).all():
        raise ValueError("Roster")
    base, a = predict(p, x)
    emit("training.csv", a, check)
    x["family"] = a.family
    x["old_family"] = a.old_family
    signal, n = axes()
    emit("axes.csv", signal, True)
    z = routine(x, base, read("axes.csv"))
    s = z[z.pool == "near"]
    picks = {name: t.id.head(5).tolist() for name, t in s.groupby("rule", sort=True)}
    if not all(k in picks for k in [*COMPS, PRIME, PANEL]):
        raise ValueError("Missing rule")
    emit("predictions.csv.gz", z, check)
    emit("lists.csv", s[s["rank"] <= 10], check)
    emit(ROUND / "picks.json", picks, check)
    emit(
        ROUND / "round.json",
        {
            "title": TITLE,
            "endpoint": ENDPOINT,
            "design": f"Retrospective. Five selections from the same {s.key.nunique()} compounds. Training relatives withheld. Drug response profiles at 5–20 µM. Prior study and published names already known.",
            "source": "research/treatment/formation_library/PLAN.md",
        },
        check,
    )
    files = [
        "PLAN.md",
        "IDENTITY.md",
        "library.csv",
        "mapping.csv",
        "verified.csv",
        "compounds.csv",
        "selected.csv.gz",
        "axes.csv",
        "training.csv",
        "inference.json",
        "predictions.csv.gz",
        "../wider_tests/compounds.csv",
        "../morphology/training.csv",
    ]
    emit(
        "frozen.json",
        {
            "inputs": {k: stamp(HERE / k) for k in files},
            "genes": n,
            "picks": stamp(ROUND / "picks.json"),
        },
        check,
    )
    print(z.groupby("pool").key.nunique().to_dict(), len(picks))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    freeze(**vars(p.parse_args()))
