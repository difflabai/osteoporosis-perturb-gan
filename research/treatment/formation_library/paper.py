"""Read the 11 published positions and verify names against the supplement."""

import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

from library import emit, read, stamp

PIN = "71491466952c7d2fb676a8b89a2ec00744b662da19ce8de51e1fcaaf16697b33"


def normalize(s):
    # Table 1 appends four abbreviations to the published names.
    s = re.sub(r"\s+\((1-5|Lef|LFM|H-8)\)$", "", s.strip())
    return re.sub(r"\s+", "", s).casefold()


def parse(file):
    if stamp(file) != PIN:
        raise ValueError("Study version")
    node = ET.parse(file).find(".//table-wrap[@id='biomedicines-10-00426-t001']")
    if node is None or node.findtext("label") != "Table 1":
        raise ValueError("Missing shortlist")
    out = []
    category = ""
    for row in node.findall(".//tr"):
        values = ["".join(c.itertext()).strip() for c in row]
        if not values or values[0] == "Rack Number":
            continue
        if len(values) == 1:
            category = {
                "Strongly induced ALP activity": "strong",
                "Moderately induced ALP activity": "moderate",
            }[values[0]]
            continue
        rack, pos, weight, name = values[:4]
        if not re.fullmatch(r"[A-H][0-9]{1,2}", pos) or not category:
            raise ValueError("Coordinates")
        loc = f"{int(rack):02d}-{pos[0]}{int(pos[1:]):02d}"
        out.append(
            {
                "location": loc,
                "category": category,
                "publication": name,
                "mass": float(weight),
            }
        )
    return verify(pd.DataFrame(out))


def verify(y):
    if (
        len(y) != 11
        or not y.location.is_unique
        or y.category.value_counts().to_dict() != {"strong": 6, "moderate": 5}
    ):
        raise ValueError("Changed membership")
    x = y.merge(
        read("library.csv")[["location", "name"]],
        on="location",
        how="left",
        validate="1:1",
    )
    if (
        x.name.isna().any()
        or not x.publication.map(normalize).eq(x.name.map(normalize)).all()
    ):
        raise ValueError(
            x.loc[
                x.publication.map(normalize) != x.name.map(normalize),
                ["publication", "name"],
            ]
        )
    return y


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    emit("reported.csv", parse(a.file), a.check)
