"""Read the published Japanese joint table of renal stage and nadir calcium."""

import hashlib
import json
import os
import re
from pathlib import Path
from urllib.request import urlopen

import numpy as np

HERE = Path(__file__).resolve().parent
STAGES = ["G1-2", "G3a", "G3b", "G4-5", "Dialysis", "eGFR >=30"]
OUTCOMES = {"any": 1, "severe": 3}
JP, TW = "PMC7016112", "PMC9914883"
TABLE_SHA = "038f515dae4e48af68c03760fce6584bb89543a3dcd85df82c0f29e3d9401d3c"


def passages(cache, pmc):
    path = cache / (pmc + ".json")
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        temp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            url = f"https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmc}/unicode"
            with urlopen(url, timeout=45) as r:
                temp.write_bytes(r.read())
            assert json.loads(temp.read_bytes())[0]["documents"][0]["passages"]
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    return json.loads(path.read_bytes())[0]["documents"][0]["passages"]


def development(cache):
    (t,) = [
        s["text"]
        for s in passages(cache, JP)
        if s["text"].startswith("Grade* of the lowest serum calcium")
    ]
    assert hashlib.sha256(t.encode()).hexdigest() == TABLE_SHA
    normalized = t.replace("\u2009", " ")
    header, *rows = normalized.split("Grade ")[0:4]
    ns = [int(n) for n in re.findall(r"\(n\s*=\s*(\d+)\)", header)]
    assert ns == [203, 104, 44, 35, 20, 121] and ns[0] == sum(ns[1:5])
    counts = np.zeros((5, 4), dtype=int)
    for grade, line in enumerate(rows, start=1):
        counts[:, grade] = [
            int(re.match(r"\d+", v.strip())[0]) for v in line.split("\t")[1:6]
        ]
    counts[:, 0] = ns[1:] - counts[:, 1:].sum(axis=1)
    assert counts.min() >= 0 and counts.sum() == 324 and counts[:, 3].sum() == 1
    return counts


def inputs(counts):
    raw = np.repeat(np.indices((5, 4)).reshape(2, -1).T, counts.ravel(), axis=0).astype(
        "<f8"
    )
    # Sequential positions in the published frequency table, not patient identifiers.
    return raw, np.arange(len(raw)), hashlib.sha256(raw.tobytes()).hexdigest()


def save(name, frame, write):
    p = HERE / name
    s = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        p.write_text(s)
    else:
        assert p.read_text() == s, name
