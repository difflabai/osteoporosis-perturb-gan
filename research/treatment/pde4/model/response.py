"""Forecast a cell-count screen with locked whole and panel osteoclast directions."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors

HERE = Path(__file__).resolve().parent
SHARED = HERE.parents[1] / "ffar4/model"
ROUND = HERE.parents[2] / "rounds" / "2026-12-12-pde4"
VECTORS = HERE.parents[1] / "biopsy/vectors.csv.gz"
VHASH = "4d636dd317c1c3453fb2da36102f5275e45bc32b3583360cc041890c552b030a"
TASK = "osteoclast"
PRIMARY = "whole_separate"
NAMES = {
    "v17": "Panel conditional",
    "direct": "Panel measured difference",
    "empirical": "Panel projected difference",
    "separate": "Panel separate",
    "whole_direct": "Whole measured difference",
    "whole_empirical": "Whole projected difference",
    "whole_separate": "Whole separate 3000",
    "whole_v17": "Whole conditional 3000",
    "conditional 750": "Whole conditional 750",
    "conditional 1500": "Whole conditional 1500",
    "separate 750": "Whole separate 750",
    "separate 1500": "Whole separate 1500",
    "resorption": "Resorption markers",
    "acp5": "ACP5 only",
    "low": "Lower concentration",
    "high": "Higher concentration",
    "tie": "Constant score",
}
# PubChem name, drug name, CID, full key, nominal concentration strings.
IDENTITIES = [
    (
        "apremilast",
        "apremilast",
        11561674,
        "IMOZEMNVLZVGJZ-QGZVFWFLSA-N",
        ("0.1", "1", "10"),
    ),
    ("alendronic%20acid", "alendronate", 2088, "OGSPWJRAVKPPFI-UHFFFAOYSA-N", ("10",)),
    ("sulfasalazine", "sulfasalazine", 5339, "NCEXYHBECQHGNR-UHFFFAOYSA-N", ("30",)),
    ("rolipram", "rolipram", 5092, "HJORMJIFDVBMOB-UHFFFAOYSA-N", ("0.1",)),
    ("roflumilast", "roflumilast", 449193, "MNDBXUUTURYVHR-UHFFFAOYSA-N", ("0.1",)),
    ("forskolin", "forskolin", 47936, "OHCQJHSOBUTRHG-KGGHGJDLSA-N", ("25",)),
]
MARKERS = [
    "CTSK",
    "CALCR",
    "SIGLEC15",
    "ACP5",
    "DCSTAMP",
    "OCSTAMP",
    "TNFRSF11A",
    "MMP9",
]
GENES = MARKERS + [
    "PDE4A",
    "PDE4B",
    "PDE4C",
    "PDE4D",
    "CREB1",
    "FDPS",
    "SP7",
    "ALPL",
    "WNT10B",
    "TNFSF11",
    "TNFRSF11B",
]
KEYS = [n + "@" + u for _, n, _, _, levels in IDENTITIES for u in levels]
HUMAN = KEYS[:5]
MOUSE = KEYS[5:]
DOSE = KEYS[:3]
SEEDS = (61, 127, 293)


def fetch(cache):
    rows = []
    for term, name, cid, key, levels in IDENTITIES:
        f = cache / (term + ".json")
        if not f.is_file():
            url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{term}/property/SMILES,InChIKey,MolecularWeight/JSON"
            with urlopen(url, timeout=50) as stream:
                data = stream.read()
        else:
            data = f.read_bytes()
        (rec,) = json.loads(data)["PropertyTable"]["Properties"]
        mol = Chem.MolFromSmiles(rec["SMILES"])
        if (
            rec["CID"] != cid
            or rec["InChIKey"] != key
            or Chem.MolToInchiKey(mol) != key
        ):
            raise ValueError("Unexpected parent " + name)
        if name == "apremilast":
            assert (
                float(rec["MolecularWeight"]) == 460.5
                and abs(Descriptors.MolWt(mol) - 460.5) < 0.1
            )
        if not f.exists():
            f.write_bytes(data)
        for level in levels:
            rows.append(
                {
                    "name": name,
                    "source": f"CID{cid}",
                    "inchikey": key,
                    "smiles": rec["SMILES"],
                    "um": level,
                }
            )
    panel = pd.DataFrame(rows)
    assert (panel.name + "@" + panel.um).tolist() == KEYS and len(set(KEYS)) == 8
    return panel


def axes(old):
    if hashlib.sha256(VECTORS.read_bytes()).hexdigest() != VHASH:
        raise ValueError("Unknown training curves")
    fit = pd.read_csv(
        VECTORS, index_col="gene", keep_default_na=False, float_precision="round_trip"
    )
    if not fit.index.is_unique or len(fit) != 19482:
        raise ValueError("Invalid feature set")
    refs = {}
    for profile, axes in old.items():
        z = dict(axes)
        for k, col in [
            ("whole_direct", "direct"),
            ("whole_empirical", "empirical"),
            ("whole_v17", "conditional 3000"),
            ("whole_separate", "separate 3000"),
        ]:
            np.testing.assert_allclose(
                z[k].values, -fit[col].values, rtol=1e-7, atol=1e-10
            )
            assert z[k].index.equals(fit.index)
            z[k] = -fit[col]
        for name in [
            "conditional 750",
            "conditional 1500",
            "separate 750",
            "separate 1500",
        ]:
            z[name] = -fit[name]
        for k, genes in [("resorption", MARKERS), ("acp5", ["ACP5"])]:
            z[k] = pd.Series(-fit.index.isin(genes).astype(float), index=fit.index)
        assert set(z) == set(NAMES) - {"high", "low", "tie"}
        refs[profile] = z
    return refs


def identify(states):
    from decisions import centered

    rows = []
    for profile, draws in states.items():
        assert set(draws) == set(SEEDS)
        for keys, label in [(DOSE, "dose"), (KEYS, "panel")]:
            for s in SEEDS:
                x = draws[s][keys]
                y = [draws[t][keys] for t in SEEDS if t != s]
                assert all(x.index.equals(t.index) for t in y)
                sim = centered(x.to_numpy()).T @ centered(
                    sum(t.to_numpy() for t in y) / len(y)
                )
                for i, key in enumerate(keys):
                    best = np.flatnonzero(sim[i] >= sim[i].max() - 1e-12)
                    match = keys[best.item()] if len(best) == 1 else "tie"
                    rows.append(
                        {
                            "profile": profile,
                            "seed": s,
                            "group": label,
                            "key": key,
                            "match": match,
                            "correct": key == match,
                            "own": sim[i, i],
                            "best_other": np.delete(sim[i], i).max(),
                        }
                    )
    return pd.DataFrame(rows)


def order(scores):
    left = dict(scores)
    if (
        len(left) != len(scores)
        or set(left) != set(HUMAN)
        or not np.isfinite(list(left.values())).all()
    ):
        raise ValueError("Incomplete human panel")
    rows = []
    while left:
        high = max(left.values())
        near = [key for key, x in left.items() if x >= high - 1e-12]
        k = min(near, key=lambda s: hashlib.sha256(s.encode()).hexdigest())
        rows.append(
            {
                "key": k,
                "rank": len(rows) + 1,
                "tie": len(near) > 1,
                "score": left.pop(k),
            }
        )
    return rows


def allocate(frame):
    rows = []
    picks = {}
    contrasts = []
    for case, part in frame.groupby("check", sort=False):
        if part.duplicated(["key", "rule"]).any():
            raise ValueError("Multiple values")
        table = part.pivot(index="key", columns="rule", values="score").loc[KEYS]
        table["high"] = [float(x.split("@")[1]) for x in KEYS]
        table["low"] = -table.high
        table["tie"] = 0.0
        assert set(table.columns) == set(NAMES) and np.isfinite(table.values).all()
        for rule, label in NAMES.items():
            ranked = order(table.loc[HUMAN, rule].to_dict())
            rows.extend(dict(rule=rule, check=case, **r) for r in ranked)
            if case == "full":
                picks[label] = [r["key"] for r in ranked[:2]]
            if rule not in ("high", "low", "tie"):
                contrasts.extend(
                    {"rule": rule, "check": case, "key": k, "score": table.at[k, rule]}
                    for k in MOUSE
                )
    return pd.DataFrame(rows), pd.DataFrame(contrasts), picks


def register(picks, write):
    spec = {
        "title": "TRAP-positive cells adjusted for total human marrow cells",
        "endpoint": "At least 20% lower ratio of group means, retaining at least 80% of total cells across the reading interval.",
        "design": "Retrospective. Two of five conditions, three concentrations of one drug. Published directions known. No erosion, survival or fracture endpoint.",
        "source": "research/treatment/pde4/PROTOCOL.md",
    }
    for name, value in [("round", spec), ("picks", picks)]:
        f = ROUND / (name + ".json")
        b = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()
        if write:
            ROUND.mkdir(exist_ok=True, parents=True)
            f.write_bytes(b)
        elif f.read_bytes() != b:
            raise ValueError(f)


def main(a):
    sys.path.insert(0, str(SHARED))
    import run_probes as r
    from decisions import aggregate, projections

    a.cache.mkdir(parents=True, exist_ok=True)
    r.save(HERE, "panel.csv", fetch(a.cache), a.plan and a.write)
    sources, refs = r.original_inputs(a.neuron, a.lung)
    from generate import run, snapshot

    sd = snapshot()
    vectors = axes(r.whole.add(TASK, HERE, refs[TASK]))
    r.GENES[TASK] = GENES
    schedule = r.generator(TASK, sources[TASK], HERE, [])
    r.plan(TASK, HERE, schedule, sd, vectors, a.plan and a.write)
    if a.plan:
        return
    if a.generate:
        run([HERE], a.device, schedule)
    samples, qa = r.decode_rows(HERE, schedule, sd)
    checks = []
    for p, d in samples.items():
        assert set(d) == set(SEEDS)
        for gene in GENES:
            checks.append(
                {
                    "profile": p,
                    "gene": gene,
                    "in_decoder": gene in d[SEEDS[0]].index,
                    "in_reference": gene in vectors[p]["whole_direct"].index,
                }
            )
    by = projections(samples, vectors)
    scores = aggregate(by)
    ranks, extra, picks = allocate(scores)
    match = identify(samples)
    for name, df in [
        ("decoding", qa),
        ("available", pd.DataFrame(checks)),
        ("scores", by),
        ("order", ranks),
        ("challenge", extra),
        ("retrieval", match),
    ]:
        r.save(HERE, name + ".csv", df, a.write)
    register(picks, a.write)
    print(
        "Primary",
        picks[NAMES[PRIMARY]],
        match[match.group == "dose"].groupby("key").correct.sum(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for arg in ["neuron", "lung", "cache"]:
        p.add_argument(arg, type=Path)
    for flag in ["write", "plan", "generate"]:
        p.add_argument("--" + flag, action="store_true")
    p.add_argument("--device", default="cuda:0")
    a = p.parse_args()
    assert not (a.plan and a.generate)
    main(a)
