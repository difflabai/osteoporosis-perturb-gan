"""File fixed treatment choices without consulting the new endpoint counts."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import pressure_infer as inf
    from pressure_infer import HERE, IDS, TYPES, P, publish, read, stamp
with local_imports():
    import second_gene_rank as r
require_local(inf, inf.hip, inf.panel, r, r.daily)
LOCK = P / "lock.json"
HCT = "hydrochlorothiazide"
AML = "amlodipine"
LIS = "lisinopril"
CLT = "chlorthalidone"
PAIRS = [(HCT, AML), (HCT, LIS), (CLT, AML), (CLT, LIS)]
FILES = ["scores.csv", "calls.csv"]
ROUND = HERE.parents[1] / "rounds" / "2026-12-21-pressure"
MAIN = "generated_joint"
PRIOR = "Thiazide prior"
DISPLAY = {"generated": "ParticleGAN", "direct": "Measured", "projected": "Compressed"}
READOUT = {
    "joint": "Both",
    "formation": "Formation",
    "breakdown": "Breakdown",
    "adjusted": "Reference subtracted",
    "odd": "Odd samples",
    "even": "Even samples",
    "positive": "Positive position",
    "negative": "Negative position",
    "uncached": "Original first position",
}


def code(name):
    if name == PRIOR:
        return PRIOR
    m, k = name.split("_", 1)
    return DISPLAY[m] + " · " + READOUT[k]


def scores(panel, tissues, values):
    if (
        not tissues[TYPES[0]].index.equals(tissues[TYPES[1]].index)
        or not panel.key.is_unique
        or set(panel.key) != set(IDS)
    ):
        raise ValueError("Unequal panel or tissues")
    output = panel[["key"]].assign(drug=panel.key.map(IDS))
    output[PRIOR] = output.drug.isin([CLT, HCT, "indapamide"]).astype(int)
    for profile in inf.hip.METHODS:
        both = {}
        for cell in TYPES:
            x = r.by_position(values[cell][profile])
            x["adjusted"] = (
                x["balanced"] - r.by_position(values[cell]["reference"])["balanced"]
            )
            v = tissues[cell][profile].to_numpy(float)
            for k, a in x.items():
                if a.shape != (len(panel), len(v)):
                    raise ValueError("Inconsistent gene panel")
                sign = -1 if cell == "formation" else 1
                s = sign * r.daily.cosine(a, v)
                if k == "balanced":
                    output[profile + "_" + cell] = s
                both.setdefault(k, []).append(s)
        for k, z in both.items():
            out = "joint" if k == "balanced" else k
            output[profile + "_" + out] = np.mean(z, axis=0)
    if (
        set(output.columns[3:]) != {p + "_" + k for p in DISPLAY for k in READOUT}
        or not np.isfinite(output.iloc[:, 2:]).all().all()
    ):
        raise ValueError("Missing or invalid score")
    return output


def choose(t):
    result = []
    data = t.set_index("drug", verify_integrity=True)
    for a, b in PAIRS:
        for k in t.columns[2:]:
            diff = data.loc[a, k] - data.loc[b, k]
            if not np.isfinite(diff):
                raise ValueError("Unresolved score")
            selected = a if diff > 0 else b if diff < 0 else min(a, b)
            result.append(
                {
                    "first": a,
                    "second": b,
                    "method": k,
                    "label": code(k),
                    "margin": diff,
                    "choice": selected,
                    "parent": data.loc[selected, "key"],
                    "tie": diff == 0,
                }
            )
    return pd.DataFrame(result)


def files():
    paths = [
        inf.RECEIPT,
        HERE / "second_gene_rank.py",
        HERE / "everyday_rank.py",
        HERE / "pressure_rank.py",
        *[P / f for f in FILES],
        ROUND / "picks.json",
        ROUND / "round.json",
    ]
    return {str(path.relative_to(HERE.parents[1])): stamp(path) for path in paths}


def frozen():
    inf.frozen()
    if json.loads(LOCK.read_text()) != files():
        raise ValueError("Changed choice")
    return [read(P / f) for f in FILES]


def run(check):
    s = scores(*inf.frozen())
    c = choose(s)
    a = c[c["first"].eq(HCT) & c.second.eq(AML)]
    picks = {v.label: [v.parent] for v in a.itertuples()}
    if len(picks) != len(a):
        raise ValueError("Ambiguous labels")
    meta = {
        "title": "Which addition to benazepril would we check for fewer hip fractures?",
        "endpoint": "Fewer people with serious hip fracture reports in the same trial and an exact 95% odds interval excluding one.",
        "design": "Retrospective. One prespecified pair. Count an unclear difference as unresolved for both arms. Other benefits and harms affect any decision.",
        "source": "research/treatment/current_v17/PRESSURE_PLAN.md",
    }
    for name, t in zip(FILES, [s, c], strict=True):
        publish(P / name, t, check)
    publish(ROUND / "round.json", meta, check)
    publish(ROUND / "picks.json", picks, check)
    publish(LOCK, files(), check)
    frozen()
    print(c[c.method.eq(MAIN)].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
