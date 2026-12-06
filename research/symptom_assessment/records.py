"""Decode fractured-limb test pain and resting pain from the postoperative trial."""

import pandas as pd

FILE = "activity-knee.xlsx"
URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0179867.s002"
SHA = "a0522186ddcc546cbb18c092939325162621858d554657641bda41a014f3d32c"
N = (45, 45)
HIGH = 4


def decode(path):
    d = pd.read_excel(path, header=25, engine="openpyxl").rename(
        columns={
            "Pain F baseline test": "baseline",
            "Pain F test Follow-up": "outcome",
            "Pain at rest baseline test": "companion",
            "Pain rest follow-up test": "followup_companion",
            "Independent mobility": "independent",
            "Completed ST sessions": "sessions",
            "Pain": "pain_limited",
            "Pain rest ST follow-up": "last_rest",
            "Pain ST follow-up": "last_training",
        }
    )
    d["key"] = d.index.map(lambda k: f"row-{k + 27}")
    d["arm"] = d.Group - 1
    return d[
        [
            "key",
            "arm",
            "baseline",
            "companion",
            "outcome",
            "followup_companion",
            "independent",
            "sessions",
            "pain_limited",
            "last_rest",
            "last_training",
        ]
    ]
