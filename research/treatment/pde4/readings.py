"""Digitization ledger for two already published studies. No underlying images redistributed."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import numpy as np
import pandas as pd
from PIL import Image

from model.response import HERE as MODEL
from model.response import HUMAN, NAMES, PRIMARY, ROUND

ROOT = MODEL.parent
PDF = "study6391542.pdf"
JPG = "10.1177_1759720X19828669-fig2.jpg"
MOUSE = {i: f"nihms-1999840-f000{i}.jpg" for i in (2, 4, 5)}
SOURCE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC6391542.1/"
NIH = "https://cdn.ncbi.nlm.nih.gov/pmc/blobs/e408/11239147/"
FILES = {
    PDF: (
        SOURCE + "PMC6391542.1.pdf",
        "daa1cc9c6da1fea6c6d15b245c61118f2c71c36a2238d6f3a7cd929a2d2dbbc8",
    ),
    JPG: (
        SOURCE + JPG,
        "a60713770173c3b938acd43c54a3f65675bdac6697fee7aa8c6753bf6cf6c517",
    ),
    MOUSE[2]: (
        NIH + "3b59af8c0536/" + MOUSE[2],
        "6910432ad81acf0030c8c54179ea4b3151ecf380e64f7632f07e0e3f6bab9053",
    ),
    MOUSE[4]: (
        NIH + "baf4a96fc616/" + MOUSE[4],
        "9638e1ee4ac02a3253b7fee79707c101d806d791e87e6cff4c66c808cbd1ba38",
    ),
    MOUSE[5]: (
        NIH + "b0e8fd2e4f1e/" + MOUSE[5],
        "6eeccdb7f4c780a6aac4e865db35ee87963bb5cf0fbd9ec09626d4f2b0b2b17d",
    ),
}
AP = ["apremilast@0.1", "apremilast@1", "apremilast@10"]
OTHER = ["apremilast@0.111", "apremilast@0.333", "apremilast@1"]
PANEL = AP + ["alendronate@10", "sulfasalazine@30"]

# Each native graph is read from canvas top left. Record the manually identified
# horizontal mean bar, not the top of the error line or a superimposed dot.
# Source, panel, endpoint, baseline row, x half width, keys, centers and tops.
# 2c is on a published ratio scale. No DMSO bar is shown, so use its unit tick.
LEDGER = [
    (
        PDF,
        "2a",
        "TRAP positive",
        200,
        7,
        PANEL,
        [174, 196, 217, 239, 260, 281],
        [115, 133, 157, 177, 195, 136],
    ),
    (
        PDF,
        "2b",
        "total",
        361,
        7,
        PANEL,
        [174, 196, 217, 239, 260, 281],
        [276, 313, 329, 340, 355, 304],
    ),
    (
        PDF,
        "2c",
        "synovial TRAP",
        189,
        12,
        OTHER,
        [383, 440, 478, 517],
        [146, 142, 144, 141],
    ),
    (
        PDF,
        "2d",
        "mouse line pit area",
        387,
        10,
        AP + ["alendronate@10"],
        [437, 469, 500, 533, 565],
        [315, 313, 320, 337, 381],
    ),
    (
        PDF,
        "2g",
        "mineralization",
        420,
        16,
        OTHER,
        [875, 923, 971, 1020],
        [378, 362, 376, 380],
    ),
    (
        JPG,
        "2a",
        "TRAP positive",
        140,
        5,
        PANEL,
        [123, 138, 153, 168, 183, 197],
        [80, 93, 110, 124, 136, 95],
    ),
    (
        JPG,
        "2b",
        "total",
        253,
        5,
        PANEL,
        [123, 138, 153, 168, 183, 197],
        [193, 219, 231, 238, 249, 213],
    ),
    (
        MOUSE[2],
        "2A",
        "differentiation",
        632,
        48,
        ["forskolin@25"],
        [306, 450],
        [421, 576],
    ),
    (
        MOUSE[2],
        "2B",
        "CTX-I per cell",
        630,
        48,
        ["forskolin@25"],
        [1255, 1399],
        [595, 281],
    ),
    (
        MOUSE[4],
        "4A",
        "differentiation",
        572,
        26,
        ["rolipram@0.1"],
        [281, 360],
        [341, 281],
    ),
    (
        MOUSE[4],
        "4B",
        "mature count",
        1290,
        26,
        ["rolipram@0.1"],
        [278, 357],
        [1044, 983],
    ),
    (
        MOUSE[4],
        "4C",
        "CTX-I per cell",
        1996,
        28,
        ["rolipram@0.1"],
        [286, 458],
        [1981, 1954],
    ),
    (
        MOUSE[5],
        "5A",
        "differentiation",
        570,
        25,
        ["roflumilast@0.1"],
        [281, 431],
        [342, 215],
    ),
    (
        MOUSE[5],
        "5B",
        "mature count",
        1303,
        25,
        ["roflumilast@0.1"],
        [265, 419],
        [1090, 1026],
    ),
    (
        MOUSE[5],
        "5C",
        "CTX-I per cell",
        1981,
        24,
        ["roflumilast@0.1"],
        [233, 533],
        [1951, 1813],
    ),
]


def load(root, fetch):
    paths = {}
    for name, (url, digest) in FILES.items():
        f = root / name
        if fetch and not f.exists():
            root.mkdir(parents=True, exist_ok=True)
            with urlopen(url, timeout=60) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Changed file on server")
            f.write_bytes(data)
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected file " + name)
        paths[name] = f
    with TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "marrow"
        subprocess.run(
            ["pdfimages", "-f", "8", "-l", "8", "-png", str(paths[PDF]), str(prefix)],
            check=True,
        )
        paths[PDF] = Path(tmp) / "marrow-000.png"
        images = {}
        for name, f in paths.items():
            with Image.open(f) as img:
                images[name] = np.asarray(img.convert("L"))
    if images[PDF].shape != (489, 1050) or images[JPG].shape != (343, 737):
        raise ValueError("Canvas changed")
    return images


def heights(images):
    result = []
    for file, panel, measure, zero, width, conditions, xs, ys in LEDGER:
        im = images[file]
        for key, x, y in zip(["control", *conditions], xs, ys, strict=True):
            # Support check for the presence of a horizontal mark near the
            # entered coordinate. Dots may cover the line. This is not an
            # independent numerical estimate of the height.
            # In 2c the DMSO reference is a unit tick, not another bar.
            h = 3 if panel == "2c" and key == "control" else width
            line = im[y - 1 : y + 2, x - h : x + h + 1]
            dark = float((line < 150).mean(axis=1).max())
            if (
                not (0 < y < zero < im.shape[0] and 0 <= x - h < x + h < im.shape[1])
                or dark < 0.48
            ):
                raise ValueError((file, panel, key, x, y, dark))
            result.append(
                {
                    "file": file,
                    "panel": panel,
                    "measure": measure,
                    "key": key,
                    "zero": zero,
                    "x": x,
                    "y": y,
                    "half_width": h,
                    "bar_support": dark,
                    "height": zero - y,
                }
            )
    return pd.DataFrame(result)


def ratio(value, ref, uncertainty=2):
    if not min(value, ref) > uncertainty >= 0:
        raise ValueError("Scale or plot lower bound")
    u = uncertainty
    return np.array([value / ref, (value - u) / (ref + u), (value + u) / (ref - u)])


def norm(t):
    result = []
    for (file, panel, measure), q in t.groupby(
        ["file", "panel", "measure"], sort=False
    ):
        ref = q.loc[q.key.eq("control"), "height"].item()
        for r in q[q.key.ne("control")].itertuples():
            m, l, h = ratio(r.height, ref)
            sign = (
                "higher"
                if l >= 1.20
                else "lower"
                if h <= 0.8
                else "within"
                if l > 0.8 and h < 1.2
                else "uncertain"
            )
            result.append(
                {
                    "file": file,
                    "panel": panel,
                    "measure": measure,
                    "key": r.key,
                    "mean": m,
                    "low": l,
                    "high": h,
                    "change20": sign,
                }
            )
    return pd.DataFrame(result)


def bound(a, b, cut=0.8):
    trap, left, right = a
    total, l, h = b
    estimate = trap / total
    low, high = left / h, right / l
    if not 0 <= low <= estimate <= high or not l <= total <= h:
        raise ValueError("Bad interval")
    call = (
        "pass"
        if high <= cut and l >= 0.8
        else "fail"
        if low > cut or h < 0.8
        else "unknown"
    )
    return {
        "trap": trap,
        "trap_low": left,
        "trap_high": right,
        "total": total,
        "adjusted": estimate,
        "adjusted_low": low,
        "adjusted_high": high,
        "total_low": l,
        "total_high": h,
        "outcome": call,
    }


def marrow(t):
    out = []
    for file in [PDF, JPG]:
        q = t[t.file.eq(file)]
        for key in PANEL:

            def get(panel, q=q, key=key):
                row = q[(q.key == key) & (q.panel == panel)]
                if len(row) != 1:
                    raise ValueError("Unpaired bars")
                return row[["mean", "low", "high"]].iloc[0].to_numpy()

            a, b = get("2a"), get("2b")
            obj = bound(a, b)
            for f in [0.1, 0.3]:
                obj[f"reduction_{int(100 * f)}"] = bound(a, b, 1 - f)["outcome"]
            out.append(dict(file=file, key=key, **obj))
    m = pd.DataFrame(out)
    for _, z in m.groupby("file"):
        np.testing.assert_allclose(
            z.set_index("key").loc[AP, "trap"], [0.79, 0.51, 0.27], atol=0.021, rtol=0
        )
    return m


def score(m, picks, order, rec, qa):
    targets = m[m.file.eq(PDF)].set_index("key", verify_integrity=True)
    if set(targets.index) != set(HUMAN) or set(picks) != set(NAMES.values()):
        raise ValueError("Condition mapping")
    hits = rec.loc[rec.group.eq("dose")].groupby("key").correct.sum().reindex(AP)
    if hits.isna().any():
        raise ValueError("Missing recovery")
    rates = []
    for key, k in NAMES.items():
        group = order[order.rule.eq(key)]
        q = group[group["check"].eq("full")].sort_values("rank")
        ids = picks[k]
        if q.key.iloc[:2].tolist() != ids or len(set(ids)) != 2:
            raise ValueError("Changed rankings")
        kept = (
            group[group["rank"].le(2)]
            .groupby("check")
            .key.apply(lambda r, ids=ids: set(r) == set(ids))
        )
        if len(kept) != 6:
            raise ValueError("Missing omission")
        t = targets.loc[ids]
        rates.append(
            {
                "method": k,
                "hits": t.outcome.eq("pass").sum(),
                "unknown": t.outcome.eq("unknown").sum(),
                "raw_20": t.trap.le(0.8).sum(),
                "retain_total": t.total_low.ge(0.8).sum(),
                "stable": int(kept.sum()) - 1,
            }
        )
    df = pd.DataFrame(rates)
    info = df.set_index("method")
    first = info.loc[NAMES[PRIMARY]]
    ref = info.loc[
        [
            NAMES[k]
            for k in [
                "whole_direct",
                "whole_empirical",
                "direct",
                "empirical",
                "high",
                "low",
            ]
        ]
    ]
    active = qa[~qa.exposure.str.startswith("blank")]
    if len(active) != 48:
        raise ValueError("Prompt coverage")
    decision = {
        "primary": NAMES[PRIMARY],
        "hits": int(first.hits),
        "omissions_retained": int(first.stable),
        "correct": {k: int(v) for k, v in hits.items()},
        "capped": int(active.capped.sum()),
        "above_noise": int(
            pd.to_numeric(
                active.exceeds_blank.replace({True: 1, False: 0, "True": 1, "False": 0})
            ).sum()
        ),
        "retest": bool(
            first.hits == 2
            and first.stable == 5
            and first.hits > (ref.hits + ref.unknown).max()
            and hits.min() >= 4
        ),
    }
    return df, decision


def save(path, obj, write):
    if isinstance(obj, dict):
        s = json.dumps(obj, indent=2, allow_nan=False) + "\n"
    else:
        s = obj.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    if write:
        path.write_text(s)
    if path.read_text() != s:
        raise ValueError("Mismatch " + str(path))


def run(root, fetch, write):
    t = heights(load(root, fetch))
    reading = norm(t)
    m = marrow(reading)
    picks = json.loads((ROUND / "picks.json").read_text())
    report, choice = score(
        m,
        picks,
        *[
            pd.read_csv(MODEL / f)
            for f in ["order.csv", "retrieval.csv", "decoding.csv"]
        ],
    )
    for name, x in [
        ("heights.csv", t),
        ("relative.csv", reading),
        ("human.csv", m),
        ("performance.csv", report),
        ("decision.json", choice),
    ]:
        save(ROOT / name, x, write)
    results = m.loc[m.file.eq(PDF), ["key", "outcome"]].rename(columns={"key": "id"})
    save(ROUND / "outcomes.csv", results, write)
    print(m.round(3).to_string(index=False))
    print(choice)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.fetch, a.write)
