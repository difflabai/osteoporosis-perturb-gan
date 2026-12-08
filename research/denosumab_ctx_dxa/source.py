"""Calibrate reviewed marker centers from the original PDF figures."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCES = {
    "italy": (
        "https://air.unimi.it/retrieve/3e6e3605-d982-4e52-8add-0f10d77e0194/189%20-%20Zol%20after%20Dmab%20withdrawal%20-%20JCEM%202024%20epub.pdf",
        "dbf52f3ea30fa71fcd8c55793bed12ef70b1f8772e7ac9f4334e8d6cfb412ffe",
        7,
        (670, 0, 1145, 335),
    ),
    "swiss": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC13452827.1/PMC13452827.1.pdf",
        "3c190dd81ff2f2e44f32cc913bdd67371d4ee2759ec289674459f14668acdb9e",
        8,
        (690, 0, 1380, 521),
    ),
}


def table(data, name, write):
    text = data.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError(f"Replay differs for {name}")


def extract(name, cache, outcomes, write):
    url, digest, page, crop = SOURCES[name]
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f"{name}.pdf"
    if not path.exists():
        content = subprocess.check_output(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "45",
                url,
            ]
        )
        assert hashlib.sha256(content).hexdigest() == digest
        path.write_bytes(content)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "figure"
        subprocess.run(
            [
                "pdfimages",
                "-f",
                str(page),
                "-l",
                str(page),
                "-j",
                str(path),
                str(prefix),
            ],
            check=True,
        )
        with Image.open(Path(tmp) / "figure-000.jpg") as fig:
            img = np.asarray(fig.convert("RGB").crop(crop))
    points = pd.read_csv(HERE / f"{name}_pixels.csv")
    assert not points.duplicated(["x", "y"]).any()
    for x, y in points[["x", "y"]].to_numpy().round().astype(int):
        assert (img[y - 5 : y + 6, x - 5 : x + 6].max(axis=2) < 90).sum() >= 6
    points = points.sort_values(["x", "y"]).reset_index(drop=True)
    records = pd.Series(np.arange(1, len(points) + 1), name="record")
    if name == "italy":
        # Ticks at 0 and 1,400 ng/L, and -20% and +20%.
        ctx = (points.x - 4.5) * 1400 / (469.5 - 4.5)
        delta = (166 - points.y) * 40 / (320.5 - 11.5)
        table(
            pd.DataFrame(
                {"record": records, "ctx_ng_l": ctx, "spine_change_percent": delta}
            ),
            "italy.csv",
            write,
        )
    else:
        # The Swiss panel uses fractions of the premenopausal upper reference limit.
        ctx = (points.x - 78.8) * 2.5 / (628.3 - 78.8)
        if outcomes:
            delta = (173.3 - points.y) * 2 / (301 - 46)
            table(
                pd.DataFrame({"record": records, "spine_tscore_change": delta}),
                "swiss_outcomes.csv",
                write,
            )
        else:
            table(
                pd.DataFrame(
                    {
                        "record": records,
                        "ctx_fraction_uln": ctx,
                        "marker": points.marker,
                    }
                ),
                "swiss_inputs.csv",
                write,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=list(SOURCES))
    p.add_argument("cache", type=Path)
    p.add_argument("--outcomes", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.cohort, a.cache, a.outcomes, a.write)
