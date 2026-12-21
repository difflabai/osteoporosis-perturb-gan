"""Freeze molecule-level responses without loading fracture outcomes."""

import argparse
import json

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

from iteration_scope import local_imports, require_local

with local_imports():
    import hip_infer as h
    from hip_infer import FRACTURES, HERE, METHODS, TYPES, P, publish, read, stamp
with local_imports():
    import second_gene_rank as r
require_local(h, r, r.daily)

RULES = ("balanced", "adjusted", "odd", "even", "uncached")
MAIN = "joint_generated"
LOCK = P / "lock.json"
FILES = [
    P / n for n in ["features.csv", "projections.csv", "checks.csv", "association.csv"]
]
INPUTS = [
    HERE / "hip_features.py",
    HERE / "second_gene_rank.py",
    HERE / "everyday_rank.py",
    h.RECEIPT,
    FRACTURES / "forecast.py",
    FRACTURES / "model/scores.csv",
]


def chemistry():
    from rdkit import Chem, DataStructs
    from rdkit.Chem import rdFingerprintGenerator

    panel = h.panel_data()
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    fp = [gen.GetFingerprint(Chem.MolFromSmiles(x)) for x in panel.smiles]
    return np.array([DataStructs.BulkTanimotoSimilarity(u, fp) for u in fp])


def direction(tissue, values, cell):
    if (
        set(values) != set(h.STATES)
        or tuple(tissue) != tuple(METHODS)
        or cell not in TYPES
    ):
        raise ValueError("Missing comparison")
    z = {s: r.by_position(v) for s, v in values.items()}
    sign = -1 if cell == "formation" else 1
    results = {}
    response = {}
    for s in METHODS:
        vec = z[s]
        vec["adjusted"] = vec["balanced"] - z["reference"]["balanced"]
        for rule in RULES:
            v = vec[rule]
            if v.shape[1] != len(tissue) or v.shape[0] != 12:
                raise ValueError("Wrong projection shape")
            response[s, rule] = v
            for weight in METHODS:
                results[s, weight, rule] = sign * r.daily.cosine(
                    v, tissue[weight].to_numpy(float)
                )
    return results, response


def summarize(panel, tissues, values, kernel, earlier):
    out = pd.DataFrame({"name": panel.name})
    info = []
    scores = {}
    vec = {}
    if not tissues[TYPES[0]].index.equals(tissues[TYPES[1]].index):
        raise ValueError("Different genes")
    for cell in TYPES:
        scores[cell], vec[cell] = direction(tissues[cell], values[cell], cell)
    details = []
    for (s, w, rule), f in scores["formation"].items():
        g = scores["breakdown"][s, w, rule]
        details.append(
            pd.DataFrame(
                {
                    "name": panel.name,
                    "profile": s,
                    "projection": w,
                    "readout": rule,
                    "formation": f,
                    "breakdown": g,
                    "joint": (f + g) / 2,
                }
            )
        )
        if w == s:
            tag = "joint" if rule == "balanced" else rule
            out[tag + "_" + s] = (f + g) / 2
            if rule == "balanced":
                out["formation_" + s] = f
                out["breakdown_" + s] = g
        elif rule == "balanced":
            out["swap_" + s + "_to_" + w] = (f + g) / 2
    for s in METHODS:
        for rule in RULES:
            a, b = [vec[cell][s, rule] for cell in TYPES]
            if not np.all(np.isfinite([a, b])):
                raise ValueError("Nonfinite response")
            agree = np.einsum("ij,ij->i", a, b) / (
                np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
            )
            for i, name in enumerate(panel.name):
                info.append(
                    {
                        "name": name,
                        "profile": s,
                        "readout": rule,
                        "formation_length": np.linalg.norm(a[i]),
                        "breakdown_length": np.linalg.norm(b[i]),
                        "agreement": agree[i],
                    }
                )
    v = out.set_index("name")
    merged = v.join(earlier, how="left", validate="1:1")
    if (
        len(merged) != 12
        or not np.isfinite(merged).all().all()
        or merged.nunique().min() < 2
    ):
        raise ValueError("Missing or constant response")
    similarity = kernel[np.triu_indices(len(panel), 1)]
    extra = []
    for name, a in merged.items():
        dist = pdist(a.to_numpy()[:, None], "cityblock")
        extra.append(
            {
                "feature": name,
                "vs_chemistry": spearmanr(-dist, similarity).statistic,
                "vs_prior": spearmanr(a, merged.v17).statistic,
                "vs_joint": spearmanr(a, v[MAIN]).statistic,
                "vs_formation": spearmanr(a, v.formation_generated).statistic,
                "vs_breakdown": spearmanr(a, v.breakdown_generated).statistic,
            }
        )
    return (
        out,
        pd.concat(details, ignore_index=True),
        pd.DataFrame(info),
        pd.DataFrame(extra),
    )


def metadata():
    return {str(p.relative_to(HERE.parent)): stamp(p) for p in [*INPUTS, *FILES]}


def frozen():
    h.frozen()
    if json.loads(LOCK.read_bytes()) != metadata():
        raise ValueError("Forecast changed")
    return read(FILES[0]).set_index("name", verify_integrity=True)


def run(check):
    panel, tissue, values = h.frozen()
    old = read(FRACTURES / "model/scores.csv")
    earlier = old[old.check.eq("full")].pivot(
        index="name", columns="rule", values="score"
    )
    for file, t in zip(
        FILES, summarize(panel, tissue, values, chemistry(), earlier), strict=True
    ):
        publish(file, t, check)
    publish(LOCK, metadata(), check)
    v = frozen()
    print(len(v), "drugs", len(v.columns), "molecular inputs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
