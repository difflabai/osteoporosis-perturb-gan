"""Assemble the three screens by chemical identity before opening osteoblast measurements."""

import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

import osteoblast_inputs as lab
from osteoblast_inputs import s

ROOT = s.HERE / "transfer"
ROUND = s.ROOT.parent / "rounds/2026-12-20-tissue-transfer"
PLAN = "b686ed11ad52859a1685979ca43b9986e5b2aa17"
L = s.LUNG / "second_donor"
N = Path(os.environ.get("NEURON", ".")) / "research/treatment"
NW = N / "wider_tests"
PRED = N.parents[1] / "paper_watch/drug_screen/results/held_out_predictions.csv"
SURVIVAL = N / "current_v17/amyloid_cross/outcomes.csv"
BASE = ["donor1", "donor2a"]
SEED = 20122026
COLUMNS = [
    "key",
    "name",
    "family",
    "unchanged",
    "modified",
    "listed",
    "nearest",
    "rna",
    "exact",
    "image",
    "count",
    "low",
    "high",
]


def check_key(key, smiles):
    if Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)) != key:
        raise ValueError("Unmatched registry structure")


def assign(t):
    if not t.key.is_unique or not t.key.is_monotonic_increasing:
        raise ValueError("Parent order")
    ids = np.random.default_rng(SEED).permutation(np.unique(t.family))
    sizes = t.groupby("family").size().reindex(ids)
    index = dict(zip(ids, range(len(ids)), strict=True))
    load = np.zeros(s.SPLITS, int)
    fold = {}
    for family, n in sizes.sort_values(ascending=False, kind="stable").items():
        j = load.argmin()
        fold[family] = j
        load[j] += n
    return t.assign(fold=t.family.map(fold), order=t.family.map(index))


def library(v):
    c = s.read(L / "compounds.csv")
    a = s.read(NW / "compounds.csv")
    labels = s.read(L / "identity.csv")
    ok = labels[labels.used].set_index("key", verify_integrity=True)
    if len(c) != 913 or len(a) != 1516 or not a.um.eq(5).all() or not c.um.eq(5).all():
        raise ValueError("Wrong study or dose")
    cols = ["key", "label", "two_sources", "smiles", "listed"]
    x = c[cols].rename(
        columns={"label": "entry", "smiles": "air_parent", "listed": "air_listed"}
    )
    if not x.entry.is_unique or not ok.loc[x.key, "name"].reset_index(drop=True).equals(
        x.entry
    ):
        raise ValueError("Airway registry mismatch")
    t = v[COLUMNS].merge(x, on="key", validate="1:1")
    x = a[["key", "smiles", "name", "listed"]].rename(
        columns={
            "smiles": "neuron_parent",
            "name": "neuron_name",
            "listed": "neuron_listed",
        }
    )
    t = t.merge(x, on="key", validate="1:1")
    parent = v.set_index("key").smiles
    for row in t.itertuples():
        for smi in [parent.loc[row.key], row.air_parent, row.neuron_parent]:
            check_key(row.key, smi)
    initial = s.read(s.LUNG / "wider_tests/compounds.csv")
    info = s.read(NW / "identity.csv").set_index("key", verify_integrity=True)
    t["strict"] = t.unchanged & t.two_sources & t.key.map(info.strict)
    t["earlier"] = t.key.isin(initial.key)
    t["any_listing"] = t[["air_listed", "neuron_listed", "listed"]].any(axis=1)
    if (
        len(t) != 587
        or t.family.nunique() != 355
        or t.earlier.sum() != 326
        or not t.key.is_unique
    ):
        raise ValueError("Coverage changed")
    return assign(t)


def measurements(t):
    q = t.copy()
    c = s.table(L / "paired.csv").set_index("entry", verify_integrity=True)
    n = s.table(NW / "outcomes.csv").set_index("key", verify_integrity=True)
    h = s.table(PRED).set_index("parent", verify_integrity=True)
    a = s.table(SURVIVAL).set_index("key", verify_integrity=True)
    for name in BASE:
        q[name] = q.entry.map(c[name])
    q["air"] = q[BASE].min(1)
    q["air_warn"] = q.air.lt(-1.96)
    q["higher"] = q.air.gt(1.96)
    np.testing.assert_array_equal(q.air_warn, q.entry.map(c.either_low))
    np.testing.assert_array_equal(q.higher, q.entry.map(c.both))
    q["atp"] = q.key.map(n.worst_viability)
    q["atp_warn"] = q.atp.lt(-1)
    np.testing.assert_array_equal(q.atp_warn, q.key.map(n.flag))
    np.testing.assert_allclose(
        q.atp, q.neuron_parent.map(h.worst_viability), atol=1e-11, rtol=1e-11
    )
    q["earlier_net"] = q.neuron_parent.map(h.network_worst_viability)
    q["tau_result"] = q.key.map(n.outcome)
    q["survival"] = q.key.map(a.survival)
    q["cell_flag"] = q.survival.lt(0.9).astype(float).where(q.survival.notna())
    q["survival_strict"] = q.key.isin(a.index[a.strict])
    np.testing.assert_array_equal(
        q.loc[q.survival.notna(), "cell_flag"].astype(bool),
        q.key[q.survival.notna()].map(a.loss),
    )
    for name in ("free_peak_min_uM", "free_peak_max_uM"):
        q[name] = q.key.map(n[name])
    if not np.isfinite(q[[*BASE, "air", "atp", "earlier_net"]]).all().all():
        raise ValueError("Missing screen")
    if q.survival.notna().sum() != 399 or not q.low.notna().equals(q["count"]):
        raise ValueError("Coverage changed")
    return q


def manifest():
    lung = [L / f for f in ["identity.csv", "compounds.csv", "paired.csv"]] + [
        s.LUNG / "wider_tests/compounds.csv"
    ]
    alz = [NW / f for f in ["compounds.csv", "identity.csv", "outcomes.csv"]] + [
        PRED,
        SURVIVAL,
    ]
    bone = [
        lab.LAB / "inputs.json",
        lab.ROOT / "inputs.json",
        s.HERE / "TRANSFER_PLAN.md",
        s.HERE / "transfer_data.py",
        ROOT / "shared.csv",
    ]
    return {
        "plan": PLAN,
        "n": 587,
        "lung": {str(f.relative_to(s.LUNG)): s.stamp(f) for f in lung},
        "neuron": {str(f.relative_to(N.parents[1])): s.stamp(f) for f in alz},
        "bone": {str(f.relative_to(s.HERE)): s.stamp(f) for f in bone},
    }


def frozen():
    if json.loads((ROOT / "inputs.json").read_text()) != manifest():
        raise ValueError("Changed inputs")
    t = s.table(ROOT / "shared.csv")
    pd.testing.assert_frame_equal(
        t, measurements(library(lab.frozen())), check_exact=True
    )
    return t


def prepare(check):
    t = measurements(library(lab.frozen()))
    s.save(ROOT / "shared.csv", t, check)
    s.save(ROOT / "inputs.json", manifest(), check)
    t = frozen()
    print(
        len(t),
        t.family.nunique(),
        t.groupby("fold").size().tolist(),
        t[["air_warn", "atp_warn", "cell_flag", "strict", "any_listing"]]
        .sum()
        .to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    prepare(p.parse_args().check)
