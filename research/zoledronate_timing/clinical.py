"""Read trial tables and score archived early-switch spine predictions."""

import argparse
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

import numpy as np
import pandas as pd

from events import HERE, table

ARMS = ("6M", "9M", "OBS", "OBS-BP", "Overall")
ITALY = HERE.parent / "denosumab_ctx_dxa"
W = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
SOURCES = {
    "supplement.bin": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC13710579.1/198_2026_8115_MOESM1_ESM.docx",
        "ae0a81a5c549cc01f3cf760056764d75645a619dbe6fbe8e8aed743a29124a66",
    ),
    "danish-registry.json": (
        "https://clinicaltrials.gov/api/v2/studies/NCT03087851",
        "1aeb41e92c00fa17211f5e927b987ba4b1e28463356668565f014fd91d327449",
    ),
}


def checked(cache, filename):
    url, digest = SOURCES[filename]
    cache.mkdir(exist_ok=True, parents=True)
    path = cache / filename
    if path.exists():
        payload = path.read_bytes()
    else:
        with urlopen(url, timeout=30) as response:
            payload = response.read()
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError(f"Source changed: {url}")
    if not path.exists():
        path.write_bytes(payload)
    return payload


def swiss_tables(payload):
    with zipfile.ZipFile(io.BytesIO(payload)) as book:
        root = ElementTree.fromstring(book.read("word/document.xml"))
    rows = []
    for tab, clock in zip(
        root.findall(".//w:tbl", W)[:2],
        ["first_infusion", "common_baseline"],
        strict=True,
    ):
        month = 12
        for tr in tab.findall("w:tr", W):
            cells = [
                "".join(n.text or "" for n in c.findall(".//w:t", W))
                for c in tr.findall("w:tc", W)
            ]
            if cells[0].startswith("Month "):
                month = int(cells[0].split()[1])
            if cells[0] not in {"Lumbar spine", "Femoral neck", "Total hip"}:
                continue
            for arm, cell in zip(ARMS, cells[1:], strict=True):
                match = re.fullmatch(
                    r"(-?[\d.]+)\s*\[(-?[\d.]+)-(-?[\d.]+)\]", cell.strip()
                )
                med, low, high = map(float, match.groups())
                assert low <= med <= high
                rows.append((clock, month, cells[0], arm, low, med, high))
    assert len(rows) == 60
    return pd.DataFrame(
        rows, columns=["followup_clock", "month", "site", "arm", "q25", "median", "q75"]
    )


def danish_tables(payload):
    measures = json.loads(payload)["resultsSection"]["outcomeMeasuresModule"][
        "outcomeMeasures"
    ]
    rows = []
    for i, label in [
        (0, "spine_6mo"),
        (2, "spine_12mo"),
        (3, "spine_24mo"),
        (1, "loss_24mo"),
        (7, "vertebral_fractures"),
    ]:
        m = measures[i]
        den = {d["groupId"]: int(d["value"]) for d in m["denoms"][0]["counts"]}
        values = m["classes"][0]["categories"][0]["measurements"]
        for v in values:
            group = v["groupId"]
            arm = {"OG000": "6M", "OG001": "9M", "OG002": "OBS"}[group]
            rows.append(
                (
                    label,
                    arm,
                    den[group],
                    m["paramType"],
                    float(v["value"]),
                    m.get("dispersionType", ""),
                    v.get("spread", ""),
                    m["timeFrame"],
                )
            )
    return pd.DataFrame(
        rows,
        columns=[
            "outcome",
            "arm",
            "registered_denominator",
            "statistic",
            "value",
            "spread_type",
            "spread",
            "followup",
        ],
    )


def forecasts():
    path = ITALY / "italy.csv"
    observed = pd.read_csv(path).spine_change_percent.to_numpy()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    yield "zero_change", "fixed", 0, np.zeros(1)
    yield "empirical", "source", 0, observed
    for method in ["primary", "challenger"]:
        for step in [750, 1500, 3000]:
            pool = []
            for seed in [22, 251]:
                with np.load(ITALY / "weights" / f"{method}-{seed}.npz") as state:
                    assert str(state["input_sha256"]) == digest
                    values = (
                        state[f"draws_{step}"][:, 1].astype(float) * state["sd"][1]
                        + state["mean"][1]
                    )
                pool.append(values)
                yield method, str(seed), step, values
            yield method, "ensemble", step, np.concatenate(pool)


def evaluate(cache, write):
    swiss = swiss_tables(checked(cache, "supplement.bin"))
    denmark = danish_tables(checked(cache, "danish-registry.json"))
    table(swiss, "swiss_bmd.csv", write)
    table(denmark, "danish_outcomes.csv", write)
    target = (
        swiss.query(
            "site == 'Lumbar spine' and arm == '6M' and month == 12 and followup_clock == 'first_infusion'"
        )[["q25", "median", "q75"]]
        .to_numpy()
        .ravel()
    )
    mean = denmark.query("outcome == 'spine_12mo' and arm == '6M'").value.item()
    rows = []
    for method, seed, step, values in forecasts():
        q = np.quantile(values, [0.25, 0.5, 0.75])
        rows.append(
            (
                method,
                seed,
                step,
                values.mean(),
                *q,
                abs(values.mean() - mean),
                np.abs(q - target).mean(),
            )
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "method",
                "seed",
                "updates",
                "mean",
                "q25",
                "median",
                "q75",
                "danish_mean_absolute_error",
                "swiss_quartile_mean_absolute_error",
            ],
        ),
        "clinical_scores.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    evaluate(args.cache, args.write)
