"""Read arm-specific outcomes from the original trial tables and coronary reanalysis."""

import argparse
import hashlib
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from study import ARMS, save

ARTICLES = {
    "focus": (
        "PMC3268062.1",
        "99603713cf9c95ce8080a55972f561e1625fd13dde2dcd2732ecd184d3f1b561",
    ),
    "coronary": (
        "PMC11409761.1",
        "5df53b05e9d2e6e6c95d511482b2a935e3f6d0504477143e918202abb8426821",
    ),
    "trife": (
        "PMC4443456.1",
        "72b883ae00b79fc78d5ceebc20fb49abd52f6ad8afb8dfad72c5b297b939c445",
    ),
    "extended": (
        "PMC4498804.1",
        "8af39b1cfa4ed5291536adc1b0bda40c4630ede654804918dc7463905d6eaa78",
    ),
}


def article(key, cache):
    ident, digest = ARTICLES[key]
    name = f"{ident}.xml"
    if cache:
        data = (cache / name).read_bytes()
    else:
        r = requests.get(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{ident}/{name}", timeout=40
        )
        r.raise_for_status()
        data = r.content
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Source changed for {name}")
    return BeautifulSoup(data, "xml")


def rows(doc, table):
    return [
        [
            " ".join(c.get_text(" ", strip=True).split())
            for c in tr.find_all(["td", "th"], recursive=False)
        ]
        for tr in doc.find("table-wrap", id=table).find_all("tr")
    ]


def row(table, label, occurrence=0):
    return [r for r in table if r[0] == label][occurrence]


def first(s):
    return int(re.match(r"\d+", s)[0])


def pair(s):
    return [int(x) for x in re.match(r"(\d+)\s*/\s*(\d+)", s).groups()]


def data(cache):
    f = article("focus", cache)
    c = article("coronary", cache)
    study = {}
    for name, doc, tab in [("focus", f, "T3"), ("coronary", c, "Tab4")]:
        t = rows(doc, tab)
        study[name] = {}
        ci = [
            "Death or inability to walk independently",
            "Inability to walk independently",
            "Death",
        ]
        for day, start in [(30, 1), (60, 5 if name == "focus" else 4)]:
            values = {}
            for i, arm in enumerate(ARMS):
                (comp, n), (dep, n1), (dead, n2) = [
                    pair(row(t, k)[start + i]) for k in ci
                ]
                if not n == n1 == n2 or (
                    (name, day, arm) != ("coronary", 30, "restrictive")
                    and comp != dep + dead
                ):
                    raise ValueError("Primary composite and its components disagree")
                # Preserve the coronary reanalysis's one-person day-30 discrepancy.
                values[arm] = {
                    "assessed": n,
                    "composite": comp,
                    "walking": n - comp,
                    "dependent": dep,
                    "dead": dead,
                }
            study[name][str(day)] = values
    for name, doc, tab in [("focus", f, "T4"), ("coronary", c, "Tab3")]:
        t = rows(doc, tab)
        study[name]["safety"] = {}
        for k, label in [
            ("mi", "Myocardial infarction"),
            (
                "acs_death",
                "Myocardial infarction, unstable angina, or in-hospital death",
            ),
            ("chf", "Physician diagnosis of congestive heart failure"),
            ("hospital_death", "In-hospital death"),
        ]:
            source = row(
                t,
                label + (" †" if name == "focus" and k in ("mi", "acs_death") else ""),
            )
            study[name]["safety"][k] = [pair(x) for x in source[1:3]]
        t = rows(doc, "T2" if name == "focus" else "Tab2")
        start = next(
            i for i, r in enumerate(t) if r[0] == "Transfusions after randomization"
        )
        categories = t[start + 1 : start + 6]
        numbers = [[first(r[i]) for r in categories] for i in [1, 2]]
        units = [int(x) for x in row(t[start:], "Total no. of units")[1:3]]
        study[name]["blood"] = [
            {
                "units": k,
                "assessed": sum(cats),
                "received": sum(cats[1:]),
                "categories": cats,
            }
            for k, cats in zip(units, numbers, strict=True)
        ]
    coronary_sizes = [
        first(x) for x in row(rows(f, "T1"), "Coronary artery disease")[1:3]
    ]
    study["coronary"]["randomized"] = coronary_sizes
    study["focus"]["randomized"] = [
        int(re.search(r"N = (\d+)", x)[1]) for x in rows(f, "T2")[0][1:3]
    ]
    d = article("trife", cache)
    func = rows(d, "T2")
    mortality = rows(d, "T3")
    trife = {}
    for name, label, col in [
        ("all", "All residents (%)", 1),
        ("nursing", "Nursing homes (%)", 4),
        ("sheltered", "Sheltered housing (%)", 7),
    ]:
        r = row(mortality, label)
        indices = [col + 1, col]
        trife[name] = {
            "n": [int(re.search(r"n = (\d+)", func[1][i])[1]) for i in indices],
            "death_30": [first(r[2]), first(r[1])],
            "death_90": [first(r[6]), first(r[5])],
            "barthel_independent_or_moderately_dependent": [
                first(row(func, "Independent or moderately dependent")[i])
                for i in indices
            ],
        }
    study["trife"] = trife
    d = article("extended", cache)
    text = " ".join(d.get_text(" ", strip=True).split())
    if not re.search(
        r"432 \(43·2%\) of 999 patients died.*409 \(40·8%\) of 1003", text
    ):
        raise ValueError("Long-term counts changed")
    t = rows(d, "T2")
    study["extended"] = {
        "overall": row(t, "Overall")[1],
        "coronary": row(t, "Coronary artery disease", 1)[1],
        "coronary_interaction_p": row(t, "Coronary artery disease")[2],
        "nursing": row(t, "Nursing home residence")[1],
        "nursing_interaction_p": row(
            t, "Nursing home residence before hospital admission"
        )[2],
    }
    return study


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    study = data(a.cache)
    save("trials", study, a.write)
    f = study["focus"]
    save(
        "focus_training",
        {
            "death30": [[f["30"][a]["dead"], f["30"][a]["assessed"]] for a in ARMS],
            "transfused": [[r["received"], r["assessed"]] for r in f["blood"]],
        },
        a.write,
    )
