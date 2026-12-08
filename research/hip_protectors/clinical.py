"""Verify trial quantities and transport observed fracture risks per fall."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
from lxml import etree
from source import csv_file, document

PMIDS = {
    "11087879": "d69590482184410c266c144ab6c81505615c905ecc75053e5d9775bf411bb33f",
    "15381506": "a8674b8597f27eab13b30fe980027cac99d6fa80842c9fd215c596dfcc17d940",
    "19137351": "f4e195ac20a52688a9fd618052c01a2c39648db1923fd7bf9b133b0cd51cae91",
}


def abstracts(cache):
    path = cache / "abstracts.xml"
    if not path.exists():
        with urlopen(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id="
            + ",".join(PMIDS)
            + "&retmode=xml",
            timeout=40,
        ) as r:
            data = r.read()
        root = etree.fromstring(data)
    else:
        data = path.read_bytes()
        root = etree.fromstring(data)
    texts = {}
    for node in root.xpath(".//PubmedArticle"):
        pmid = node.xpath(".//PMID/text()")[0]
        text = " ".join(
            " ".join("".join(x.itertext()).split())
            for x in node.xpath(".//Abstract/AbstractText")
        )
        assert hashlib.sha256(text.encode()).hexdigest() == PMIDS[pmid]
        texts[pmid] = text
    assert set(texts) == set(PMIDS)
    if not path.exists():
        path.write_bytes(data)
    return texts


def tables(cache):
    def pdf(name):
        return subprocess.check_output(
            ["pdftotext", "-layout", str(document(cache, name)), "-"], text=True
        )

    k, h, n = pdf("korall.pdf"), pdf("hamburg.pdf"), pdf("norway.pdf")
    abstracts_by_id = abstracts(cache)
    fin = abstracts_by_id["11087879"]
    assert (
        "four subjects had a hip fracture (among 1034 falls)" in fin
        and "nine subjects had a hip fracture (among 370 falls)" in fin
    )
    b = abstracts_by_id["15381506"]
    assert (
        "85 hip fractures in the intervention homes and 163 in the control homes" in b
    )
    assert "1.05 (95% CI 0.77, 1.43" in b
    assert (
        "0.375" in abstracts_by_id["19137351"]
        and "0.37;" in abstracts_by_id["19137351"]
    )
    # The Norwegian types are distinct and the 96 unclassified falls (2 fractures) are left out.
    for pat in [
        r"590 of the 2926 falls were categorized as",
        r"852 as hard protected",
        r"1388 as",
        r"eight in soft protected falls, 11 in hard protected",
        r"45 in unprotected falls",
    ]:
        assert re.search(pat, n, re.I), pat
    falls = [
        ("Finland", "protected", 1034, 4),
        ("Finland", "unprotected", 370, 9),
        ("Norway", "soft", 590, 8),
        ("Norway", "hard", 852, 11),
        ("Norway", "unprotected", 1388, 45),
    ]
    events = re.search(r"^\s*Hip\s+(\d+)\s+0\.33\s+(\d+)\s+0\.92", k, re.M)
    assert (
        events
        and "n=2,108 falls occurred with hip protectors" in k
        and "n=1,412 falls occurred without hip protectors" in k
    )
    falls.extend(
        [
            ("Canada", "protected", 2108, int(events[1])),
            ("Canada", "unprotected", 1412, int(events[2])),
        ]
    )

    def fractions(label):
        ln = next(line for line in h.splitlines() if line.strip().startswith(label))
        return [(int(a), int(b)) for a, b in re.findall(r"(\d+)/(\d+)\s+\(\d+%\)", ln)]

    who = fractions("Fallers who used hip protector")
    wear = fractions("Falls in which hip protector was used")
    fractures = re.search(r"^No of hip fractures\s+(\d+)\s+(\d+)", h, re.M)
    people = re.search(
        r"^No \(%\) of residents with hip fractures\s+(\d+)\s+\([^)]+\)\s+(\d+)",
        h,
        re.M,
    )
    assert fractures and people and len(who) == len(wear) == 2
    trial = []
    for i, arm in enumerate(("offer", "control")):
        trial.append(
            dict(
                target="hamburg_" + arm,
                residents=[459, 483][i],
                ever_wore=who[i][0],
                fallers=who[i][1],
                worn_falls=wear[i][0],
                all_falls=wear[i][1],
                fractures=int(fractures[i + 1]),
                people_fractured=int(people[i + 1]),
            )
        )
    return pd.DataFrame(
        falls, columns=["study", "exposure", "falls", "hip_fractures"]
    ), pd.DataFrame(trial)


def audit_bounds(trial):
    """Sharp limits given each faller has at least one fall, and the ever-worn count."""
    out = trial[["target", "fallers", "ever_wore", "all_falls", "worn_falls"]].copy()
    out["minimum_worn"] = out.ever_wore
    out["maximum_worn"] = (out.all_falls - (out.fallers - out.ever_wore)).where(
        out.ever_wore > 0, 0
    )
    assert out.worn_falls.between(out.minimum_worn, out.maximum_worn).all()
    out["lower_coverage"] = out.minimum_worn / out.all_falls
    out["upper_coverage"] = out.maximum_worn / out.all_falls
    return out


def transfer(falls, trial):
    rows = []
    canada = falls.query("study=='Canada'").set_index("exposure")
    for study in ("Finland", "Norway"):
        source = falls[falls.study == study]
        exposed = source[source.exposure != "unprotected"]
        bare = source[source.exposure == "unprotected"].iloc[0]
        rw = exposed.hip_fractures.sum() / exposed.falls.sum()
        ru = bare.hip_fractures / bare.falls
        pooled = source.hip_fractures.sum() / source.falls.sum()
        for name, row in canada.iterrows():
            r = rw if name == "protected" else ru
            for method, risk in [("separate", r), ("pooled", pooled)]:
                rows.append(
                    (
                        study,
                        "canada_" + name,
                        method,
                        risk * row.falls,
                        row.hip_fractures,
                    )
                )
        local = (
            canada.loc["unprotected", "hip_fractures"]
            / canada.loc["unprotected", "falls"]
        )
        rows.append(
            (
                study,
                "canada_protected",
                "local_unprotected_rr",
                local * rw / ru * canada.at["protected", "falls"],
                canada.at["protected", "hip_fractures"],
            )
        )
        for a in trial.itertuples():
            for method, pred in [
                ("separate", rw * a.worn_falls + ru * (a.all_falls - a.worn_falls)),
                ("pooled", pooled * a.all_falls),
            ]:
                rows.append((study, a.target, method, pred, a.fractures))
    return pd.DataFrame(
        rows,
        columns=[
            "source",
            "target",
            "method",
            "forecast_fractures",
            "observed_fractures",
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    falls, trial = tables(a.cache)
    for frame, name in [
        (falls, "fall_fractures.csv"),
        (trial, "randomized_arms.csv"),
        (audit_bounds(trial), "audit_bounds.csv"),
        (transfer(falls, trial), "fracture_transfer.csv"),
    ]:
        csv_file(frame, name, a.write)
