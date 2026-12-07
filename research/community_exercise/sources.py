"""Re-extract clinical counts from published PDFs and NCBI BioC tables."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
PDFS = {
    "source.pdf": (
        "https://www.oregon.gov/oha/PH/PREVENTIONWELLNESS/SAFELIVING/FALLPREVENTION/Documents/TaiChiandFallReductions.pdf",
        "40c6d40b9fb086a81dfc6aa8a64b24d6bb8998db16fef237a0b4bf6f216c203e",
    ),
    "oregon.pdf": (
        "https://sites.bu.edu/geriatricsfellowship/files/2019/09/Vivians-Article-October.pdf",
        "c622878d08c9ae02c69534306d1d8f9d8f9d9d1dac6d103e80983bb8c783ad01",
    ),
}
ARTICLES = {
    "30208396": "PMC6233748",
    "30768195": "PMC6484587",
    "37097767": "PMC10128158",
    "30629121": "PMC6696718",
    "39972017": "PMC11839976",
}


def fetch(path, url):
    if path.exists():
        return path.read_bytes()
    for attempt in range(4):
        try:
            with urlopen(url, timeout=40) as response:
                data = response.read()
            if path.suffix == ".bioc":
                json.loads(data)
                time.sleep(1)
            path.write_bytes(data)
            return data
        except HTTPError as error:
            if error.code not in (429, 502, 503, 504) or attempt == 3:
                raise
            retry_after = error.headers.get("Retry-After", "")
            time.sleep(int(retry_after) if retry_after.isdigit() else 10 * 2**attempt)


def pdf_page(path, page):
    return subprocess.check_output(
        ["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(path), "-"],
        text=True,
    )


def joined(cell):
    return " ".join(" ".join(cell.itertext()).split())


def extract(cache):
    for name, (url, digest) in PDFS.items():
        assert hashlib.sha256(fetch(cache / name, url)).hexdigest() == digest
    early = pdf_page(cache / "source.pdf", 5)
    with (ROOT / "development.csv").open() as stream:
        source = list(csv.DictReader(stream))
    for label, columns in [
        ("Any falls", ("one", "two", "three_plus")),
        ("Participants reporting one fall", ("one",)),
        ("Participants reporting two falls", ("two",)),
        ("Participants reporting three or more falls", ("three_plus",)),
    ]:
        row = next(line.split(label)[1] for line in early.splitlines() if label in line)
        values = [int(x) for x in re.findall(r"(\d+) \(\d+\)", row)]
        assert values == [sum(int(arm[key]) for key in columns) for arm in source]
    sizes = re.search(r"Falls\s+\(N ¼ (\d+)\)\s+\(N ¼ (\d+)\)", early)
    assert list(map(int, sizes.groups())) == [int(arm["assessed"]) for arm in source]
    for arm in source:
        assert int(arm["assessed"]) == sum(
            int(arm[k]) for k in ("zero", "one", "two", "three_plus")
        )
    flow = pdf_page(cache / "oregon.pdf", 3)
    n = list(map(int, re.findall(r"(\d+) Randomized to", flow)))
    completed = list(map(int, re.findall(r"(\d+) Completed primary outcome", flow)))
    assert sum(n) == 670 and sum(completed) == 664

    tables = {}
    paragraphs = {}
    for pmid, pmc in ARTICLES.items():
        url = f"https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmc}/unicode"
        doc = json.loads(fetch(cache / f"{pmid}.bioc", url))[0]["documents"][0]
        assert doc["id"] == pmc.removeprefix("PMC") or doc["id"] == pmc
        paragraphs[pmid] = " ".join(p["text"] for p in doc["passages"] if p.get("text"))
        for p in doc["passages"]:
            if p["infons"].get("type") != "table":
                continue
            tab = ElementTree.fromstring(p["infons"]["xml"])
            tables[p["infons"]["id"]] = [
                [joined(c) for c in r] for r in tab.findall(".//tbody/tr")
            ]

    def rows(table, label):
        return [r[1:] for r in tables[table] if r[0] == label]

    def counts(table, label, num, index=0):
        return [
            int(c.split()[0].replace(",", "")) for c in rows(table, label)[index][:num]
        ]

    six = "ioi180059t2"
    one, two, three = [counts(six, k, 3) for k in ("1", "2", "≥3")]
    any_fall = counts(six, "Any", 3)
    follow = "zoi180338t2"
    admissions = re.search(
        r"total of (\d+) fall-related hospital admissions.*?by (\d+) participants.*?\((\d+) \[.*? (\d+) \[.*? (\d+) \[",
        paragraphs["30768195"],
    )
    assert admissions
    admission_total, admitted_people, *admission_counts = map(int, admissions.groups())
    assert (
        sum(admission_counts) == admission_total and admitted_people <= admission_total
    )
    data = {}
    for i, arm in enumerate(("tai_chi", "multimodal", "stretch")):
        assert any_fall[i] == one[i] + two[i] + three[i]
        assert counts(six, "Serious c", 3)[i] == counts(follow, "Serious b", 3)[i]
        assert counts(six, "Moderate b", 3)[i] == counts(follow, "Moderate a", 3)[i]
        data[arm] = {
            "n": n[i],
            "complete_fall_followup": completed[i],
            "fall_counts": [n[i] - any_fall[i], one[i], two[i], three[i]],
            "total_falls": counts(six, "Total falls, No. (mean) [SD]", 3)[i],
            "moderate_injuries_6m": counts(follow, "Moderate a", 3)[i],
            "moderate_injuries_12m": counts(follow, "Moderate a", 3, 1)[i],
            "serious_injuries_6m": counts(follow, "Serious b", 3)[i],
            "serious_injuries_12m": counts(follow, "Serious b", 3, 1)[i],
            "person_months_12m": counts(follow, "Person-months of observation", 3)[i],
            "fall_related_admissions_12m": admission_counts[i],
            "total_cost_usd_2016_17": counts(
                "T1", ["TJQMBB d", "Multimodal c", "Stretching"][i], 1
            )[0],
        }
    assert "n = 457" in paragraphs["37097767"].replace(" ", " ")
    kuopio = {}
    fracture = rows(
        "TB3", "Number and type of fracture, n Hip Clinical vertebrae Wrist Other"
    )[0]
    for i, arm in enumerate(("control", "combined_exercise")):
        sites = list(map(int, fracture[i].split()))
        assert sum(sites[1:]) == sites[0]
        kuopio[arm] = {
            "n": 457,
            "any_fall": counts("TB2", "Fallers during follow-up, n (%)", 2)[i],
            "total_falls": counts(
                "TB2",
                "All recorded falls, n (%) Rate per 1,000 person years, (95CI%)",
                2,
            )[i],
            "any_injury": counts("TB3", "Women with injurious fall, n (%)", 2)[i],
            "any_fracture": counts("TB3", "Women with fall related fracture, n (%)", 2)[
                i
            ],
            "fractures": dict(
                zip(
                    ("all", "hip", "clinical_vertebral", "wrist", "other"),
                    sites,
                    strict=True,
                )
            ),
        }
    medications = {}
    for key in ("0–1 drug", "2–3 drugs", "4 or more drugs"):
        group = {}
        for treatment, suffix in [
            ("exercise", " Intervention"),
            ("control", " No intervention"),
        ]:
            sample, fractures, days = rows("Tab4", key + suffix)[0]
            falls = rows("Tab3", key + suffix)[0]
            group[treatment] = {
                "fracture_n": int(sample),
                "women_with_fracture": int(fractures.split()[0]),
                "mean_fracture_followup_days": int(days),
                "fall_n": int(falls[0]),
                "fall_events": int(falls[2]),
                "falls_per_1000_person_years": int(falls[3].split("/")[0]),
            }
        medications[key] = group
    return {
        "oregon": data,
        "oregon_admitted_people_12m": admitted_people,
        "kuopio": kuopio,
        "kuopio_medication_groups": medications,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    path = ROOT / "trials.json"
    output = json.dumps(extract(args.cache), indent=2) + "\n"
    if args.write:
        path.write_text(output)
    else:
        assert path.read_text() == output
