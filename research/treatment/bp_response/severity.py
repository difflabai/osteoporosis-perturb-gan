"""Summarize the clinical table independently of any expression file."""

import argparse
import hashlib
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from headers import save
from pairwise import fixed

NAME = "pnas.2316871121.sapp.pdf"
SHA = "c375255c73bd36d507f9adcdb4bb8605ccccb6bc9b77a04d0f7e5c5ba228d1e5"


def appendix(folder):
    path = folder / NAME
    if not path.is_file():
        url = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10895260.1/" + NAME
        r = requests.get(url, timeout=90)
        r.raise_for_status()
        assert hashlib.sha256(r.content).hexdigest() == SHA
        folder.mkdir(exist_ok=True, parents=True)
        path.write_bytes(r.content)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    entries = [r for r in text.splitlines() if "Female" in r and "/" in r]
    assert len(entries) == 17
    assert (
        "Normal" in entries[2]
        and "BP-Success" in entries[7]
        and "BP-Failure" in entries[13]
    )
    observations = []
    for i, line in enumerate(entries[5:]):
        a, b = line.split("Female")
        bmi, s0, f0, s1, f1, _ = b.replace("/", " ").split()
        age = int(a.split()[-1])
        observations.append(
            [
                age,
                float(bmi),
                *[float(v) if v != "-" else np.nan for v in (s0, f0, s1, f1)],
            ]
        )
    data = pd.DataFrame(
        observations,
        columns=[
            "age",
            "bmi",
            "spine_initial",
            "femur_initial",
            "spine_final",
            "femur_final",
        ],
    )
    data["success"] = np.arange(len(data)) < 5
    return data


def summarize(d):
    x = d.copy()
    x["lower_initial"] = x[["spine_initial", "femur_initial"]].min(axis=1)
    x["spine_change"] = x.spine_final - x.spine_initial
    x["femur_change"] = x.femur_final - x.femur_initial
    out = []
    for code, group in [(True, "BP-Success"), (False, "BP-Failure")]:
        z = x[x.success == code]
        row = {
            "group": group,
            "n": len(z),
            "mean_age": z.age.mean(),
            "mean_bmi": z.bmi.mean(),
            "mean_lower_initial": z.lower_initial.mean(),
            "one_or_more_site_gains": int(
                ((z.spine_change > 0) | (z.femur_change > 0)).sum()
            ),
            "two_observed_gains": int(
                ((z.spine_change > 0) & (z.femur_change > 0)).sum()
            ),
            "final_at_or_below_threshold": int(
                (z[["spine_final", "femur_final"]].min(axis=1) <= -2.5).sum()
            ),
        }
        for site in ["spine", "femur"]:
            v = z[site + "_change"]
            row.update(
                {
                    site + "_initial_n": z[site + "_initial"].count(),
                    site + "_initial_mean": z[site + "_initial"].mean(),
                    site + "_pairs": v.count(),
                    site + "_mean_change": v.mean(),
                    site + "_gained": int((v > 0).sum()),
                }
            )
        out.append(row)
    summary = pd.DataFrame(out)
    stats = []
    for key, direction in [
        ("age", -1),
        ("bmi", 1),
        ("lower_initial", 1),
        ("femur_initial", 1),
        ("spine_initial", 1),
    ]:
        subset = x.dropna(subset=[key])
        y = subset.success.astype(float).to_numpy()
        stats.append(
            {
                "variable": key,
                "direction": direction,
                "n": len(y),
                "pairs": int(y.sum() * (1 - y).sum()),
                "auc": fixed(subset[key].values * direction, y[None, :]).item(),
            }
        )
    return summary, pd.DataFrame(stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    opt = p.parse_args()
    for key, table in zip(
        ["severity", "clinical_ranks"], summarize(appendix(opt.folder)), strict=True
    ):
        save(key, table, opt.write)
        print(table.round(3).to_string(index=False))
