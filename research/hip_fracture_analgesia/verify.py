"""Check held-out isolation and independently reconcile the workbook with the trial tables."""

import argparse
import copy
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from predict import predict_fold
from source import ROOT
from study import ARMS, participants, training

PAPER = "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0275793&type=manuscript"


def verify_splits():
    people = participants()
    for fold in range(5):
        masked = copy.deepcopy(people)
        for row in masked:
            if row["fold"] == fold:
                row["motor_grade"] = None
                row["movement_pain"][1:] = [None] * 5
        ids, labels, values = training(masked, fold)
        assert len(set(ids)) == 40 and np.bincount(labels).tolist() == [20, 20]
        assert not set(ids).intersection(p["row"] for p in people if p["fold"] == fold)
        assert predict_fold(people, fold) == predict_fold(masked, fold)
        digest = hashlib.sha256(
            json.dumps([ids, labels.tolist(), values.tolist()]).encode()
        ).hexdigest()
        for variant in ["primary", "challenger"]:
            for seed in [22, 251]:
                receipt = json.loads(
                    (ROOT / "fits" / f"fold{fold}-{variant}-{seed}.json").read_text()
                )
                assert (
                    receipt["training_rows"] == ids
                    and receipt["training_sha256"] == digest
                )


def verify_tables(xml):
    root = ET.fromstring(xml)
    summaries = json.loads((ROOT / "results.json").read_text())["summaries"]

    def table(number):
        t = root.find(f".//table-wrap[@id='pone.0275793.t00{number}']")
        return [
            [" ".join(v.itertext()).strip() for v in row.findall("td")]
            for row in t.findall(".//tr")
            if row.findall("td")
        ]

    movement = table(2)[-6:]
    opioids = table(3)
    strength = table(4)

    def leading(cell):
        return int(re.match(r"\d+", cell).group())

    for arm, summary in summaries.items():
        col = 1 + int(arm == "FICB")  # published column order is PENG first
        assert [leading(r[-(4 - col)]) for r in movement] == summary[
            "movement_pain_medians"
        ]
        assert [
            leading(next(r for r in opioids if r[0].startswith(key))[col])
            for key in ("24 h post", "24–48 h")
        ] == summary["median_fentanyl_ug"]
        assert [
            leading(next(r for r in strength if r[0] == key)[col])
            for key in ("No block", "Paresis", "Paralysis")
        ] == summary["motor_grades"]
    assert set(summaries) == set(ARMS)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paper-xml", type=Path)
    a = p.parse_args()
    verify_splits()
    if a.paper_xml:
        data = a.paper_xml.read_bytes()
    else:
        with urlopen(PAPER, timeout=30) as response:
            data = response.read()
    verify_tables(data)
    print(
        "All five fold exclusions and the published pain, motor and opioid summaries agree"
    )
