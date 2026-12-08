"""Recover VERO's nested marginal fracture counts from its posted results."""

import hashlib
import json
from pathlib import Path

import numpy as np
import requests

HERE = Path(__file__).resolve().parent
ARMS = ("teriparatide", "bisphosphonate")
SITES = ("vertebral", "nonvertebral")
TITLES = {
    "vertebral": (
        "Proportion of Participants With New Vertebral Fractures",
        "Proportion of Participants With New Moderate and/or Severe Vertebral Fractures",
    ),
    "nonvertebral": (
        "Proportion of Participants With Pooled Fragility and Traumatic Non-Vertebral Fractures",
        "Proportion of Participants With Non-Vertebral Fragility Fractures",
    ),
}
EXPECTED = {
    "vertebral": [[488, 2, 26], [469, 1, 63]],
    "nonvertebral": [[640, 15, 25], [623, 19, 38]],
}
WEIGHTS = np.array([1, 8, 8])


def read(cache):
    cache.mkdir(exist_ok=True, parents=True)
    file = cache / "NCT01709110.json"
    if not file.exists():
        r = requests.get(
            "https://clinicaltrials.gov/api/v2/studies/NCT01709110", timeout=35
        )
        r.raise_for_status()
        file.write_bytes(r.content)
    d = json.loads(file.read_bytes())
    assert d["protocolSection"]["identificationModule"]["nctId"] == "NCT01709110"
    measures = d["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    by_title = {x["title"]: x for x in measures}
    rows = {}
    for site, (any_title, sub_title) in TITLES.items():
        pairs = []
        for title in [any_title, sub_title]:
            m = by_title[title]
            assert m["timeFrame"] == "Baseline through 24 Months"
            names = {v["title"]: v["id"] for v in m["groups"]}
            ids = [names["Teriparatide"], names["Risedronate"]]
            n = {v["groupId"]: int(v["value"]) for v in m["denoms"][0]["counts"]}
            y = {
                v["groupId"]: int(v["value"])
                for v in m["classes"][0]["categories"][0]["measurements"]
            }
            pairs.append((np.array([n[i] for i in ids]), np.array([y[i] for i in ids])))
        (total, any_events), (sub_total, sub) = pairs
        np.testing.assert_array_equal(total, sub_total)
        values = np.column_stack([total - any_events, any_events - sub, sub])
        np.testing.assert_array_equal(values, EXPECTED[site])
        rows.update(
            {(site, arm): counts for arm, counts in zip(ARMS, values, strict=True)}
        )
    return rows


def training(counts):
    categories = np.repeat(np.arange(3), counts * WEIGHTS)
    # train_ids in the shared archive are category labels here. No participant IDs were released.
    digest = hashlib.sha256(
        np.asarray(counts, dtype="<i8").tobytes() + WEIGHTS.astype("<i8").tobytes()
    ).hexdigest()
    return categories[:, None].astype(float), categories, digest


def save(frame, name, write):
    p = HERE / name
    content = frame.to_csv(index=False, float_format="%.17g")
    if write:
        p.write_text(content)
    elif content != p.read_text():
        raise ValueError(f"Source or result differs from {name}")
