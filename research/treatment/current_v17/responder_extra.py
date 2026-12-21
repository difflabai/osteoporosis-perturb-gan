"""Recover two DXA summaries with separate source, cohort and precision checks."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from iteration_scope import local_imports, require_local

with local_imports():
    import responder_data as base
    from outside_search import canonical, get, rows, save, stamp, write
    from responder_fetch import FIELDS
    from responder_screen import HERE, OUT
require_local(base)
EXTRA = OUT / "extra"
ADDED = EXTRA / "sources.csv"
INDEX = EXTRA / "inputs.json"
TRIALS = {
    "NCT00091793": (
        "b4a1d6b52b764a25fef81f8e40cfa1cd62727b779fb3504326adb19ffe575ed9",
        "deno",
        "08c37c0648e24025dd33f8787270106637faa11c9e7eb766ac30f3b758830458",
        "https://endorama.gr/wp-content/uploads/2024/10/Effects-of-Denosumab-on-Bone-Mineral-Density-and-Bone-Turnover-in-Postmenopausal-Women.pdf",
        1,
        0,
        1,
        24,
        "denosumab",
    ),
    "NCT01343004": (
        "5eba4bd6af74904fd5d5b0948ca157661140bdd9a295f31fccb1d10eaad97fb6",
        "abaloresponse",
        "93d6330b3b48b62275ad459c2f1099345b355aa1dc3e365b925baa6343c91cae",
        "https://careaccess.com.br/assets/pdfs/Bone-Mineral-Density-Response-Rates.pdf",
        2,
        1,
        0,
        18,
        "abaloparatide",
    ),
}


def plate(image):
    a = np.asarray(image.convert("L"))
    if a.shape != (2027, 1034):
        raise ValueError("Unexpected dimensions")

    def centers(mask):
        i = np.flatnonzero(mask)
        return np.array(
            [
                g.mean()
                for g in np.split(i, np.flatnonzero(np.diff(i) > 1) + 1)
                if len(g)
            ]
        )

    ticks = centers((a[:601, 129:141] < 236).sum(axis=1) > 5)
    if len(ticks) != 11 or not np.allclose(np.diff(ticks), 46, rtol=0, atol=1):
        raise ValueError("Bad axis")
    y0 = ticks[-1]

    def height(y):
        return 100 * (y0 - y) / (y0 - ticks[0])

    # The last group in panel A. Placebo is an outline. Abaloparatide is solid black.
    edges = centers((a[:601, 950:961] < 220).sum(axis=1) > 8)
    black = np.flatnonzero((a[:601, 971:982] < 220).sum(axis=1) > 8)
    if len(edges) != 3 or abs(edges[-1] - y0) > 2:
        raise ValueError("Outline missing")
    sections = np.split(black, np.flatnonzero(np.diff(black) > 1) + 1)
    bar = max(sections, key=len)
    if len(bar) < 400 or abs(bar[-1] - y0) > 2:
        raise ValueError("Missing solid bar")
    return float(height(bar[0])), float(height(edges[-2]))


def chart(pdf):
    with tempfile.TemporaryDirectory() as dest:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "3",
                "-l",
                "3",
                "-j",
                str(pdf),
                str(Path(dest) / "panel"),
            ],
            check=True,
        )
        with Image.open(Path(dest) / "panel-001.jpg") as im:
            return plate(im)


def manifest():
    return {
        p.relative_to(HERE).as_posix(): stamp(p)
        for p in [
            HERE / "RESPONDERS_EXTRA_PLAN.md",
            Path(__file__),
            OUT / "inputs.json",
            ADDED,
            EXTRA / "pairs.csv",
            EXTRA / "no_figure" / "pairs.csv",
            EXTRA / "events.csv",
            EXTRA / "flow.csv",
        ]
    }


def locked():
    base.locked()
    if json.loads(INDEX.read_bytes()) != manifest():
        raise ValueError("Additional reports changed")
    return rows(EXTRA / "pairs.csv")


def results(folder, docs, download):
    raw = []
    events = []
    flow = []
    more = []
    for n, (checksum, paper, digest, url, idx, ai, bi, t, drug) in TRIALS.items():
        src = folder / "additional" / (n + ".json")
        pdf = docs / (paper + ".pdf")
        if download and not src.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            src.write_bytes(canonical(get("studies/" + n, {"fields": FIELDS})))
        if stamp(src) != checksum or stamp(pdf) != digest:
            raise ValueError("Changed article or record")
        obj = json.loads(src.read_bytes())
        if obj["protocolSection"]["identificationModule"]["nctId"] != n:
            raise ValueError("Wrong trial")
        z = obj["resultsSection"]
        m = z["outcomeMeasuresModule"]["outcomeMeasures"][idx - 1]
        summary = base.observation(
            m, {"left": str(ai), "right": str(bi), "x_row": "1"}, "x"
        )
        if (
            "Lumbar Spine" not in summary["name"]
            or "Placebo" != summary["right"]
            or not summary["left"].lower().count(drug)
        ):
            raise ValueError("Treatment or site")
        if paper == "deno":
            # Bone et al., page 2153. Proportion of women with a strictly positive gain.
            a, b = 96, 39
            where = "p 2153, right column"
            if [summary[k + "_value"] for k in base.SITES] != [6.5, -0.6]:
                raise ValueError("Table 2")
        else:
            a, b = chart(pdf)
            where = "p 139, Fig 2A, lumbar spine at 18 months"
            if [summary[k + "_value"] for k in base.SITES] != [9.20, 0.48] or [
                round(a),
                round(b),
            ] != [95, 54]:
                raise ValueError("Check figure")
        raw.append(
            {
                "trial": n,
                "record_sha256": checksum,
                "endpoint": idx,
                "paper": url,
                "article_sha256": digest,
                "location": where,
                "active": a,
                "placebo": b,
                "rounded_active": round(a),
                "rounded_placebo": round(b),
                "source_population": summary["population"],
            }
        )
        pair = {
            "trial": n,
            "drug": drug.capitalize(),
            "ingredients": drug,
            "visit": f"{t} months",
            "format": "rate",
            "key": drug,
        }
        for s, p in zip(base.SITES, [a, b], strict=True):
            pair.update(
                {
                    s: summary[s],
                    s + "_mean": summary[s + "_value"],
                    s + "_mean_n": summary[s + "_n"],
                    s + "_people": "",
                    f"{s}_response_n": "",
                    s + "_pct": round(p),
                    s + "_no_worse": "",
                }
            )
        pair.update(x=pair["left_mean"] - pair["right_mean"], y=round(a) - round(b))
        more.append(pair)
        for arm in z["adverseEventsModule"]["eventGroups"]:
            item = {"trial": n, "arm": arm["id"], "title": arm["title"]}
            for what in ("serious", "deaths"):
                if what + "NumAffected" in arm:
                    events.append(
                        dict(
                            **item,
                            measure=what,
                            people=arm[what + "NumAffected"],
                            n=arm[what + "NumAtRisk"],
                        )
                    )
        stream = z["participantFlowModule"]
        for arm in stream["groups"]:
            for p in stream["periods"]:
                for rec, sub in [
                    ("milestones", "achievements"),
                    ("dropWithdraws", "reasons"),
                ]:
                    for line in p.get(rec, []):
                        for cell in line[sub]:
                            if cell["groupId"] == arm["id"] and "numSubjects" in cell:
                                flow.append(
                                    {
                                        "trial": n,
                                        "arm": arm["id"],
                                        "title": arm["title"],
                                        "period": p["title"],
                                        "measure": line["type"],
                                        "people": cell["numSubjects"],
                                    }
                                )
    return raw, more, events, flow


def run(folder, docs, check, download):
    if not folder or not docs:
        if not check or download:
            raise ValueError("Supply source data")
        locked()
        return
    if download and (check or folder.resolve().is_relative_to(HERE.parents[2])):
        raise ValueError("Review mode or target")
    start = base.locked()
    if len({r["key"] for r in start}) != 3:
        raise ValueError("Check original sample")
    raw, added, events, flow = results(folder, docs, download)
    out = start + added
    if len({r["key"] for r in out}) != 5 or len({r["trial"] for r in out}) != 9:
        raise ValueError("Check independence")
    save(ADDED, raw, check)
    save(EXTRA / "pairs.csv", out, check)
    save(EXTRA / "no_figure" / "pairs.csv", out[:-1], check)
    save(EXTRA / "events.csv", events, check)
    save(EXTRA / "flow.csv", flow, check)
    write(
        INDEX, (json.dumps(manifest(), indent=2, sort_keys=True) + "\n").encode(), check
    )
    locked()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("docs", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--download", action="store_true")
    run(**vars(cli.parse_args()))
