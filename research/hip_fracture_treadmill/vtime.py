"""Recover fall events and recurrent fallers in the independent V-TIME trial."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
from statsmodels.stats.proportion import confint_proportions_2indep

from sources import table

URL = "https://ndownloader.figshare.com/files/69817782"
HASH = "817e16da2b4deabd6d67a0f307141f6e9ac923d9fbe4b39d384951a8a0918286"


def review(path, write):
    if not path.exists():
        with urlopen(URL, timeout=45) as r:
            data = r.read()
        assert hashlib.sha256(data).hexdigest() == HASH
        path.write_bytes(data)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASH
    txt = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"], capture_output=True, check=True
    ).stdout.decode()
    section = txt.split("Total # of      TT", 1)[1].split("Falls           TT", 1)[0]
    rows = []
    for label, pattern in [
        ("ordinary", r"^([^\n]+)"),
        ("virtual_reality", r"TT\+VR\s+((?:\d+\s+){7}\d+)"),
    ]:
        counts = list(map(int, re.findall(r"\d+", re.search(pattern, section)[1])))
        assert len(counts) == 8
        line = next(
            v
            for v in section.splitlines()
            if "100%" in v and (("TT+VR" in v) == (label == "virtual_reality"))
        )
        people = list(map(int, re.findall(r"(\d+) \([^)]*%\)", line)))
        assert len(people) == 8
        assert all(
            a == sum(b)
            for a, b in [
                (counts[0], counts[1:4]),
                (counts[4], counts[5:]),
                (people[0], people[1:4]),
                (people[4], people[5:]),
            ]
        )
        for i, g in enumerate(
            ["all", "idiopathic_falls", "mild_cognitive_impairment", "parkinsons"]
        ):
            rows.append((label, g, people[i], counts[i], counts[i + 4], people[i + 4]))
    frame = pd.DataFrame(
        rows,
        columns=[
            "training",
            "group",
            "analyzed",
            "pre_falls",
            "post_falls",
            "post_recurrent_fallers",
        ],
    )
    table(frame, "vtime_counts.csv", write)
    comparisons = []
    for group, part in frame.groupby("group"):
        x = part.set_index("training")
        a, n = x.loc["virtual_reality", ["post_recurrent_fallers", "analyzed"]]
        b, m = x.loc["ordinary", ["post_recurrent_fallers", "analyzed"]]
        lo, hi = confint_proportions_2indep(
            a, n, b, m, method="newcomb", compare="diff"
        )
        comparisons.append((group, a / n - b / m, lo, hi))
    table(
        pd.DataFrame(
            comparisons,
            columns=["group", "recurrent_faller_risk_difference", "low", "high"],
        ),
        "vtime_recurrent.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    review(a.pdf, a.write)
