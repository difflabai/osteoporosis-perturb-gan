"""Sensitivity to measured RNA concentration, cell line and removal of individual genes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_bridge_rank as br
    from calibration_core import unit
    from formation_bridge_rank import ROOT, WIDE, F, publish, r, read
require_local(br, r)
P = F / "checks"
LEVELS = ROOT / "cell_checks/doses.csv"
MODES = list(r.PAIRS)


def panel():
    obs = read(WIDE / "outcomes.csv")
    dose = read(LEVELS)
    if not dose.number.is_unique or len(dose) != 20 or not dose.uM.gt(0).all():
        raise ValueError("Invalid level table")
    view = obs.merge(dose, on="number", how="left", validate="1:1")
    if len(view) != 79 or view.uM.notna().sum() != 18:
        raise ValueError("Unexpected number of records")
    return view


def matches(t, um):
    if (
        not np.isfinite(um)
        or um <= 0
        or not t.pert_dose.gt(0).all()
        or not t.sig_id.is_unique
    ):
        raise ValueError("Concentration or identity mismatch")
    z = t.assign(distance=np.abs(np.log2(t.pert_dose / um)).round(11))
    z = z.sort_values(["cell_iname", "distance", "pert_dose", "sig_id"])
    dose = z.groupby("cell_iname").pert_dose.transform("first")
    return z[z.pert_dose.eq(dose) & z.distance.le(1)].copy()


def check_inputs(folder, keys):
    info = read(WIDE / "sources.csv.gz")
    t = info[info.usable & info.key.isin(keys)].copy()
    if not (
        t.sig_id.is_unique
        and t.pert_time.eq(24).all()
        and t.qc_pass.eq(1).all()
        and t.pert_dose.between(0.1, 20).all()
    ):
        raise ValueError("Changed sources")
    rows = pd.Index(np.load(folder / "rows.npy"))
    t["pos"] = rows.get_indexer(t.row)
    if t.pos.lt(0).any():
        raise ValueError("Missing line")
    ref = read(folder / "meta.csv")
    ids = ref.set_index("sig_id", verify_integrity=True).loc[t.sig_id]
    for k in ("pert_dose", "key", "row", "cell_iname"):
        np.testing.assert_array_equal(t[k].to_numpy(), ids[k].to_numpy())
    data = np.load(folder / "values.npy", mmap_mode="r")
    genes = pd.Index(np.load(folder / "genes.npy"))
    if data.shape != (len(rows), len(genes)) or not genes.is_unique:
        raise ValueError("Changed axes")
    return t, data, genes


def line_means(z, values, columns):
    x = unit(values[z.pos.to_numpy()][:, columns])
    return pd.DataFrame(x, index=z.cell_iname).groupby(level=0, sort=True).mean()


def shared(keys):
    z = read(WIDE / "vectors.csv.gz")
    q = (
        z[z.pool.eq(r.NEAR)]
        .drop(columns="pool")
        .set_index("key", verify_integrity=True)
        .loc[keys]
    )
    a = read(F / "differences.csv.gz").set_index("gene", verify_integrity=True)
    b = read(r.OUT / "differences.csv.gz").set_index("gene", verify_integrity=True)
    genes = q.columns.intersection(a.index).intersection(b.index)
    if len(genes) != 947:
        raise ValueError("Unpaired coverage")
    return q, genes, -a.loc[genes, MODES].to_numpy().T


def ranks(scores, keys):
    if not np.isfinite(scores).all() or not keys.is_unique or len(keys) != len(scores):
        raise ValueError("Bad scores")
    idx = np.lexsort((keys.to_numpy(), -scores))
    return np.argsort(idx) + 1


def line_checks(means):
    if len(means) == 0:
        raise ValueError("No matching profiles")
    yield "all", "", means.mean(0).to_numpy()
    for name, row in means.iterrows():
        yield "one", name, row.to_numpy()
        if len(means) > 1:
            yield "omit", name, means.drop(name).mean(0).to_numpy()


def check_level(means, genes, weight, reference, keys, key, version):
    output = []
    j = keys.get_loc(key)
    for op, name, line in line_checks(means):
        y = r.unit(line[genes]) @ r.unit(weight).T
        for k, method in enumerate(MODES):
            values = reference[:, k].copy()
            values[j] = y[k]
            rank = int(ranks(values, keys)[j])
            entry = {
                "key": key,
                "version": version,
                "state": method,
                "operation": op,
                "cell": name,
                "score": y[k],
                "rank": rank,
            }
            output.append(entry)
    return output


def without(x, w, keys, genes, ids):
    rows = []
    for j, gene in enumerate(genes):
        mask = np.arange(len(genes)) != j
        scores = r.unit(x[:, mask]) @ r.unit(w[:, mask]).T
        for k, method in enumerate(MODES):
            place = ranks(scores[:, k], keys)
            for key in ids:
                rows.append(
                    {
                        "state": method,
                        "gene": gene,
                        "key": key,
                        "rank": place[keys.get_loc(key)],
                    }
                )
    return pd.DataFrame(rows)


def run(folder, check):
    lock = br.frozen()
    first = lock[
        lock.pool.eq(r.NEAR)
        & lock.fraction.eq(1)
        & lock.rule.eq(br.MAIN)
        & lock["rank"].le(5)
    ]
    data = panel()
    keys = pd.Index(data.loc[data.near, "key"], name="key")
    full, names, w = shared(keys)
    ix = full.columns.get_indexer(names)
    x = full.to_numpy()[:, ix]
    scores = r.unit(x) @ r.unit(w).T
    for k, method in enumerate(MODES):
        block = lock[
            lock.pool.eq(r.NEAR)
            & lock.fraction.eq(1)
            & lock.rule.eq(br.RNA["formation", method])
        ]
        ordered = block.set_index("key", verify_integrity=True).loc[keys]
        np.testing.assert_allclose(ordered.score, scores[:, k], atol=2e-12, rtol=0)
        np.testing.assert_equal(ordered["rank"].to_numpy(), ranks(scores[:, k], keys))
    meta, values, genes = check_inputs(folder, data.key)
    lm = genes.get_indexer(full.columns)
    if (lm < 0).any():
        raise ValueError("Missing landmark")
    summary = []
    line = []
    sources = []
    for row in data.itertuples(index=False):
        sub = meta[meta.key.eq(row.key)]
        ref = matches(sub, 3)
        if (row.key in keys) != bool(len(ref)):
            raise ValueError("Changed original coverage")
        detail = {
            "key": row.key,
            "name": row.name,
            "number": row.number,
            "picked": row.key in set(first.key),
            "low": row.outcome,
            "metabolic": row.flag,
            "level": row.uM,
            "measured": row.near,
            "profiles": len(sub),
            "reference_lines": ref.cell_iname.nunique(),
            "nearest": np.nan,
            "fold": np.nan,
            "within_two": None,
            "within_25": None,
            "study_lines": None,
        }
        groups = {"reference": ref}
        if pd.notna(row.uM):
            near = matches(sub, row.uM)
            groups["study"] = near
            detail.update(
                within_two=bool(len(near)),
                within_25=bool(near.distance.le(np.log2(1.25) + 1e-11).any()),
                study_lines=near.cell_iname.nunique(),
            )
            if len(sub):
                best = (
                    sub.assign(dist=np.abs(np.log2(sub.pert_dose / row.uM)).round(11))
                    .sort_values(["dist", "pert_dose"])
                    .iloc[0]
                )
                detail.update(
                    nearest=best.pert_dose,
                    fold=max(best.pert_dose / row.uM, row.uM / best.pert_dose),
                )
        for v, a in groups.items():
            if a.empty:
                continue
            sources.append(
                a[["key", "cell_iname", "pert_dose", "sig_id"]].assign(version=v)
            )
            if row.key not in keys:
                continue
            means = line_means(a, values, lm)
            if v == "reference":
                np.testing.assert_allclose(
                    full.loc[row.key].to_numpy(),
                    unit(means.mean(0).to_numpy()),
                    atol=2e-12,
                    rtol=0,
                )
            line.extend(check_level(means, ix, w, scores, keys, row.key, v))
        summary.append(detail)
    hits = data.loc[data.outcome.eq("pass") & data.near, "key"].tolist()
    gene = without(x, w, keys, names, hits)
    for name, tab in [
        ("levels.csv", pd.DataFrame(summary)),
        ("lines.csv.gz", pd.DataFrame(line)),
        ("sources.csv.gz", pd.concat(sources, ignore_index=True)),
        ("genes.csv.gz", gene),
    ]:
        publish(P / name, tab, check)
    print(
        "Checked",
        len(keys),
        "original scores and",
        len(gene),
        "ranks covering",
        len(names),
        "genes",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    run(**vars(parser.parse_args()))
