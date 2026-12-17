"""Cross-check exported up/down labels, duplicated PubChem identifiers and well-level counts."""

import argparse
import gzip

import h5py
import numpy as np
import pandas as pd

from common import DATA, DRUGS, HERE, OLD, hashes, read, registry, save
from get_keys import tab
from register import FILES
from response import FULL, H5, axes, opposition
from shortlist import verify


def orientation():
    labels = pd.read_parquet(DATA / DRUGS).set_index("label").cid.astype(int)
    frame = registry()
    with h5py.File(DATA / H5) as h:
        genes = pd.Index(h["var/_index"].asstr()[:])
        loc = pd.Index([int(r.split("::")[0]) for r in h["obs/_index"].asstr()[:]])
        by_cid = frame[frame.role.isin(["listed", "no features", "development"])].copy()
        obs = by_cid[by_cid.metadata].set_index("CID")
        rows = {}
        for r in by_cid.itertuples():
            v = h["layers/logFC"][loc.get_loc(r.CID), :]
            if r.key in rows and not np.array_equal(rows[r.key], v, equal_nan=True):
                raise ValueError("Effects differ for identical structures")
            rows[r.key] = v
        maps = {}
        with gzip.open(DATA / "sets.gz", "rt") as f:
            for line in f:
                z = line.rstrip("\n").split("\t")
                label, side = z[0].split("::THP-1::::24H::10uM ")
                if side not in ("up", "down"):
                    raise ValueError("Invalid direction")
                cid = labels.loc[label]
                if cid in obs.index:
                    maps.setdefault(cid, {})[side] = z[2:]
        if set(maps) != set(obs.index):
            raise ValueError("Missing terms")
        out = []
        for cid, term in sorted(maps.items()):
            key = obs.loc[cid, "key"]
            v = rows[key]
            for side, names in sorted(term.items()):
                j = genes.get_indexer(names)
                values = v[j[j >= 0]] * (1 if side == "up" else -1)
                out.append(
                    {
                        "CID": cid,
                        "key": key,
                        "side": side,
                        "source": len(names),
                        "unmatched": int(sum(j < 0)),
                        "verified": int(sum(values > 0)),
                        "other": int(sum(~(values > 0))),
                    }
                )
    return pd.DataFrame(out)


def counts(h, x, index):
    a, b = h["X/indptr"][index : index + 2]
    v = h["X/data"][a:b]
    if v.sum() != x.loc[index, "psbulk_counts"] or v.sum() <= 0 or v.min() < 0:
        raise ValueError("Read depth check")
    y = np.zeros(h["X"].attrs["shape"][1])
    ix = h["X/indices"][a:b]
    if len(np.unique(ix)) != len(ix):
        raise ValueError("Repeated gene positions")
    y[ix] = np.log2(1 + v * 1e6 / v.sum())
    return y


def companion():
    rows = []
    for r in read(HERE / "more_levels.csv").dropna(subset=["key"]).itertuples():
        with h5py.File(DATA / f"vc{r.run}.h5ad") as h:
            x = tab(h)
            x.is_control = x.is_control.astype(bool)
            x = x[x.cell_type.eq("CVCL_0006") & x.pert_time_h.eq(24)]
            chosen = x[~x.is_control & x.pubchem_cid.eq(r.CID)]
            (plate,) = chosen.plate.unique()
            ref = x[(x.plate == plate) & x.is_control & x.perturbagen.eq("DMSO")]
            if len(ref) < 6:
                raise ValueError("Not enough controls")
            samples = pd.concat([ref, chosen])
            if not samples.sample_id.is_unique:
                raise ValueError("Repeated observation")
            g = tab(h, "var")
            good = g[~g.symbol.duplicated(keep=False)].copy()
            a = axes()
            a = a.loc[a.index.isin(good.symbol)]
            if len(a) < 800:
                raise ValueError("Too few genes")
            idx = good.set_index("symbol").loc[a.index].index
            if not a.index.equals(idx):
                raise ValueError("Gene order")
            positions = pd.Series(good.index, index=good.symbol).loc[a.index].values
            z = np.stack([counts(h, x, i)[positions] for i in samples.index])
        n = len(ref)
        for i, item in enumerate(samples.itertuples()):
            o = {
                "key": r.key,
                "CID": r.CID,
                "name": r.name,
                "stock": r.name_stock,
                "exact": r.exact,
                "plate": plate,
                "well": item.well,
                "controls": n,
                "control": item.is_control,
                "level": item.pert_dose_uM,
                "depth": item.psbulk_counts,
            }
            ctrls = z[:n][np.arange(n) != i]
            for prefix, loc in [("", np.mean), ("median_", np.median)]:
                v = z[i] - loc(ctrls, axis=0)
                for col in ["direct", "separate", "external"]:
                    o[prefix + col] = opposition(v[None, :], a[col])[0][0]
            rows.append(o)
    out = pd.DataFrame(rows)
    limits = out[out.control].groupby("CID").direct.max()
    out["solvent_max"] = out.CID.map(limits)
    out["old_cut"] = out.direct.gt(OLD)
    out["above_both"] = out.old_cut & out.direct.gt(out.solvent_max)
    return out.sort_values(["key", "level", "well"])


def main(check):
    verify()
    hashes(
        {
            **FILES,
            H5: FULL,
            "sets.gz": "ed239d4bb0d543febba7a0ead558a63f63c35b982e724794cb63ef0011e774a7",
        }
    )
    t = orientation()
    print(t[["source", "unmatched", "verified", "other"]].sum().to_dict())
    if t.other.sum():
        raise ValueError("Gene directions disagree")
    save("orientation.csv", t, check)
    u = companion()
    print(
        u[~u.control]
        .groupby("name")
        .agg({"direct": ["size", "max"], "old_cut": "sum", "above_both": "sum"})
    )
    save("six_levels.csv", u, check)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    main(cli.parse_args().check)
