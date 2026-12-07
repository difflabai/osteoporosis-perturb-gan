"""Rebuild the two training groups from the original trial without reading target outcomes."""

import argparse
import hashlib
import sys
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import table

URL = "https://ndownloader.figshare.com/files/7276397"
SHA256 = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"
EXPECTED = 70


def measurements(path):
    frame = (
        pd.read_excel(path, usecols=["Participant code", "FAC_T1", "FAC_T2"])
        .dropna(subset=["Participant code"])
        .set_index("Participant code")
        .astype("Int64")
    )
    for col in frame:
        if not frame[col].dropna().isin(range(6)).all():
            raise ValueError("Invalid ambulation category")
    return pd.DataFrame({"checkpoint": frame.FAC_T1 < 4, "shortfall": frame.FAC_T2 < 4})


def source_file(path):
    if not path.exists():
        request = Request(URL, headers={"User-Agent": "difflab-study-reproduction/1"})
        with urlopen(request, timeout=90) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Unexpected download digest")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected source digest")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="Path to the trial file, downloaded if missing"
    )
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows = measurements(source_file(args.source))
    if len(rows) != EXPECTED or not rows.index.is_unique or rows.index.hasnans:
        raise ValueError("Unexpected participant inventory")
    counts, flow = [], []
    for profile in (0, 1):
        members = rows.loc[rows.checkpoint == profile, "shortfall"]
        assessed = members.dropna()
        counts.append([profile, len(assessed), int(assessed.sum())])
        flow.append([profile, len(members), len(assessed)])
    flow.append(
        [
            "unavailable",
            int(rows.checkpoint.isna().sum()),
            int(rows.loc[rows.checkpoint.isna(), "shortfall"].notna().sum()),
        ]
    )
    table(HERE / "development.csv", ["profile", "n", "events"], counts, args.write)
    table(
        HERE / "source_flow.csv",
        ["profile", "participants", "outcome_available"],
        flow,
        args.write,
    )


if __name__ == "__main__":
    main()
