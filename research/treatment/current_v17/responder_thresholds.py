"""Check thresholds in other reports, without adding model inputs or trials."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from iteration_scope import local_imports, require_local

with local_imports():
    import responder_check as counts
    from outside_search import rows, save, stamp, write
    from responder_screen import HERE, OUT
require_local(counts)
DEST = OUT / "thresholds.csv"
INDEX = OUT / "thresholds.json"


def sections(edge):
    if len(edge) == 0:
        raise ValueError("No edges")
    return np.split(edge, np.flatnonzero(np.diff(edge) > 1) + 1)


def centers(mask):
    return np.array([x.mean() for x in sections(np.flatnonzero(mask))])


ARTICLE = "https://careaccess.com.br/assets/pdfs/Bone-Mineral-Density-Response-Rates.pdf#page=3"
SHA = "93d6330b3b48b62275ad459c2f1099345b355aa1dc3e365b925baa6343c91cae"
TRIAL = "NCT01343004"


def panel(a):
    ticks = centers((a[:, 129:141] < 236).sum(axis=1) > 5)
    if len(ticks) != 11 or not np.allclose(np.diff(ticks), 46, rtol=0, atol=2):
        raise ValueError("Axis")
    base = ticks[-1]

    def pct(k):
        return float(100 * (base - k) / (base - ticks[0]))

    outline = centers((a[:, 950:961] < 220).sum(axis=1) > 8)
    if (
        len(outline) != 3
        or abs(outline[-1] - base) > 2
        or not ticks[0] <= outline[-2] < base
    ):
        raise ValueError("Check placebo")
    runs = sections(np.flatnonzero((a[:, 971:982] < 220).sum(axis=1) > 8))
    bar = max(runs, key=len)
    if len(bar) < 300 or abs(bar[-1] - base) > 2:
        raise ValueError("Check drug")
    return pct(bar[0]), pct(outline[-2])


def missing(x, n, N):
    if not 0 < n <= N or not 1 <= x <= 99:
        raise ValueError("Range")
    return (x - 1) * n / N, ((x + 1) * n + 100 * (N - n)) / N


def extract(source, data):
    caption = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "3", "-l", "3", str(source), "-"]
    ).decode()
    if not all(
        k in caption for k in ("n = 650", "n = 614, 616, and 617", "18", "lumbar spine")
    ):
        raise ValueError("Caption")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "3",
                "-l",
                "3",
                "-j",
                str(source),
                str(Path(tmp) / "plate"),
            ],
            check=True,
        )
        with Image.open(Path(tmp) / "plate-001.jpg") as im:
            img = np.array(im.convert("L"))
    if img.shape != (2027, 1034):
        raise ValueError("Image size")
    (record,) = [v for v in data["comparison"] if v["trial"] == TRIAL]
    a, b = int(record["left_started"]), int(record["right_started"])
    if (a, b) != (824, 821):
        raise ValueError("Allocation")
    out = []
    for cut, lo, hi in [(0, 0, 601), (3, 645, 1284), (6, 1320, 1980)]:
        r, p = panel(img[lo:hi])
        ra, rb = missing(r, 617, a)
        pa, pb = missing(p, 650, b)
        out.append(
            {
                "gain_above_pct": cut,
                "drug_estimate": r,
                "placebo_estimate": p,
                "gap_estimate": r - p,
                "precision_min": r - p - 2,
                "precision_max": r - p + 2,
                "drug_scanned": 617,
                "drug_assigned": a,
                "placebo_scanned": 650,
                "placebo_assigned": b,
                "extreme_low": ra - pb,
                "extreme_high": rb - pa,
            }
        )
    (z,) = [r for r in rows(OUT / "extra" / "sources.csv") if r["trial"] == TRIAL]
    if z["article_sha256"] != SHA or (
        out[0]["drug_estimate"],
        out[0]["placebo_estimate"],
    ) != (float(z["active"]), float(z["placebo"])):
        raise ValueError("Check original reading")
    for k in ["drug_estimate", "placebo_estimate"]:
        x = [s[k] for s in out]
        if x != sorted(x, reverse=True):
            raise ValueError("Check inclusions")
    return out


def manifest():
    return {
        "article": ARTICLE,
        "source_sha256": SHA,
        "inputs": {
            p.relative_to(HERE).as_posix(): stamp(p)
            for p in [
                HERE / "RESPONDERS_THRESHOLDS_PLAN.md",
                Path(__file__),
                OUT / "checks.json",
                DEST,
            ]
        },
    }


def locked():
    counts.locked()
    if json.loads(INDEX.read_text()) != manifest():
        raise ValueError("Changed thresholds")
    return rows(DEST)


def run(source, check):
    if not source:
        if not check:
            raise ValueError("Supply the published file")
        return locked()
    if stamp(source) != SHA:
        raise ValueError("Wrong source")
    result = extract(source, counts.locked())
    save(DEST, result, check)
    write(
        INDEX, (json.dumps(manifest(), indent=2, sort_keys=True) + "\n").encode(), check
    )
    return locked()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
