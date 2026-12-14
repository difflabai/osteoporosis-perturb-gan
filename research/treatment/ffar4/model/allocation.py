"""Pick one agonist per rule from the pre-erosion forecasts."""

import argparse
import itertools
import json

import numpy as np
import pandas as pd

from probes import ASSAY, HERE, save

ROUND = HERE.parents[2] / "rounds" / "2026-12-12-ffar4-erosion"
NAMES = {
    "v17": "Conditional ParticleGAN",
    "empirical": "Observed components",
    "direct": "Observed RNA",
    "separate": "Separate ParticleGAN",
    "target": "Target abundance",
    "constant": "Tied scores",
    "erosion": "Erosion regression",
    "imaging": "Measured nuclear signal",
    "whole_v17": "Conditional full RNA",
    "whole_empirical": "Component full RNA",
    "whole_direct": "Direct full RNA",
    "whole_separate": "Separate full RNA",
}
IMAGE = "imaging"
CHECKS = ["full", "omit_day9", "omit_oc_like", "omit_61", "omit_127", "omit_293"]
INFO = {
    "title": "Osteoclast erosion at 10 µM",
    "endpoint": "At least 20% lower median eroded area than vehicle across the complete reading range.",
    "design": "One pick among four agonists. Price et al. 2025, Figure 5E. Retrospective calibration on known published directions. The imaging comparator uses the same study. This endpoint cannot establish cell survival, protection against fracture or safety.",
    "source": "research/treatment/ffar4/model/ALLOCATION.md",
}


def identities():
    df = pd.read_csv(HERE / "panel.csv", dtype=str)
    df = df[df.um.eq("10") & df.name.isin(ASSAY)].set_index("name")
    assert df.index.is_unique and df.inchikey.is_unique and set(df.index) == set(ASSAY)
    return (df.inchikey + "@10uM").to_dict()


def prepare(forecast, imaging):
    a = (
        imaging[["name", "agonist_drop_pct"]]
        .copy()
        .rename(columns={"agonist_drop_pct": "score"})
    )
    a = a.assign(check="full", rule=IMAGE)
    b = pd.concat([forecast[["name", "rule", "check", "score"]], a], ignore_index=True)
    if set(b.rule) != set(NAMES) or not np.isfinite(b.score).all():
        raise ValueError("Incomplete set of rules")
    for rule, rows in b.groupby("rule"):
        expected = ["full"] if rule in {"target", "constant", IMAGE} else CHECKS
        if (
            set(rows.check) != set(expected)
            or set(rows.name) != set(ASSAY)
            or len(rows) != len(expected) * len(ASSAY)
            or rows.duplicated(["check", "name"]).any()
        ):
            raise ValueError(
                "Each comparator must score every intervention exactly once per check"
            )
    b["id"] = b.name.map(identities())
    b["method"] = b.rule.map(NAMES)
    b = b.sort_values(
        ["check", "method", "score", "id"],
        ascending=[True, True, False, True],
        ignore_index=True,
    )
    g = b.groupby(["check", "rule"], sort=False)
    b["rank"] = g.score.rank(method="average", ascending=False)
    b["picked"] = g.cumcount() == 0
    b["unique_lead"] = b["rank"] == 1
    return b


def allocations(b):
    chosen = b[b.picked & b.check.eq("full")]
    assert set(chosen.method) == set(NAMES.values()) and len(chosen) == len(NAMES)
    names = {r.method: [r.id] for r in chosen.itertuples()}
    pairs = []
    for a, c in itertools.combinations(names, 2):
        pairs.append({"method": a, "other": c, "common": int(names[a] == names[c])})
    return names, pd.DataFrame(pairs)


def frozen(folder, name, data, write):
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if write:
        folder.mkdir(exist_ok=True, parents=True)
        p = folder / name
        if (folder / "outcomes.csv").exists():
            raise ValueError("Outcomes already recorded")
        if p.exists() and p.read_text() != text:
            raise ValueError("Existing allocation differs")
        p.write_text(text)
    else:
        assert (folder / name).read_text() == text


def run(write=False):
    b = prepare(pd.read_csv(HERE / "forecast.csv"), pd.read_csv(HERE / "imaging.csv"))
    selected, overlap = allocations(b)
    frozen(ROUND, "picks.json", selected, write)
    frozen(ROUND, "round.json", INFO, write)
    save(HERE, "allocation.csv", b, write)
    save(HERE, "overlap.csv", overlap, write)
    print(
        b[b.picked & b.check.eq("full")][["rule", "name", "rank", "score"]].to_string(
            index=False
        )
    )
    return b


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)
