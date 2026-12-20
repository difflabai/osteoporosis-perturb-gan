"""Separate reported serious fractures under randomized assignments from cell activity."""

import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "anticoagulants"
LAB = HERE.parent
sys.path.insert(0, str(LAB / "trial_events"))
from compare import interval

# Pin complete assignments. The second drug in a title can be a placebo.
TRIALS = {
    "NCT00262600": (
        "RE-LY",
        "Dabigatran",
        "c1976bfc1921a758a3adcf991d74bd38a4df7feb26a6036d893f00b3ea80d8ae",
        {
            "Dabigatran 110 mg": "110 mg",
            "Dabigatran 150 mg": "150 mg",
            "Warfarin": "control",
        },
    ),
    "NCT00403767": (
        "ROCKET AF",
        "Rivaroxaban",
        "32c2833abf5bff1b5b4b765389bc3c3b5e21ea156bc1c92ad416e065f986a784",
        {"Rivaroxaban": "treated", "Warfarin": "control"},
    ),
    "NCT00412984": (
        "ARISTOTLE",
        "Apixaban",
        "f4a7e2529b32b0ea6aec876ff1733a130f80e9ddcb168332d926e0228ac0ca0d",
        {"Apixaban": "treated", "Warfarin": "control"},
    ),
    "NCT00781391": (
        "ENGAGE AF",
        "Edoxaban",
        "f98b42fd31ff9cfdf6eb8a3f47b837c921f1e464dba187f9cd816e25aefff6ed",
        {
            "Warfarin/Placebo Edoxaban": "control",
            "High Dose Edoxaban/Placebo Warfarin": "higher",
            "Low Dose Edoxaban/Placebo Warfarin": "lower",
        },
    ),
}
INDEX = next(iter(TRIALS))
SITE = ["hip fracture", "femoral neck fracture", "femur fracture"]
KEY = "CHEMBL539697"
FORM = "CHEMBL48361"
PRECURSOR = "KSGXQBZTULBEEQ-UHFFFAOYSA-N"
ACTIVE = "YBSJFWOBGCMAKL-UHFFFAOYSA-N"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def emit(file, o, check):
    if isinstance(o, list):
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(o[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(o)
        s = buf.getvalue()
    else:
        s = json.dumps(o, allow_nan=False, indent=2, sort_keys=True) + "\n"
    p = OUT / file
    if check:
        if s.encode() != p.read_bytes():
            raise ValueError("Changed " + file)
    else:
        OUT.mkdir(exist_ok=True)
        p.write_text(s, encoding="utf-8")


def extract(key, raw):
    if sha(raw) != TRIALS[key][2]:
        raise ValueError("Registry version changed for " + key)
    v = json.loads(raw)
    p = v["protocolSection"]
    r = v["resultsSection"]
    design = p["designModule"]["designInfo"]
    if (
        p["identificationModule"]["nctId"] != key
        or design.get("allocation") != "RANDOMIZED"
        or design.get("interventionModel") != "PARALLEL"
    ):
        raise ValueError("Wrong trial or design")
    e = r["adverseEventsModule"]

    def relevant(label):
        return [a for a in e[label] if "fractur" in a["term"].casefold()]

    data = {
        "id": key,
        "updated": p["statusModule"]["lastUpdatePostDateStruct"]["date"],
        "title": p["identificationModule"]["briefTitle"],
        "frame": e.get("timeFrame"),
        "threshold": e["frequencyThreshold"],
        "description": e.get("description"),
        "groups": [
            {k: x[k] for k in ["id", "title", "seriousNumAtRisk"]}
            for x in e["eventGroups"]
        ],
        "serious": relevant("seriousEvents"),
        "other": relevant("otherEvents"),
    }
    if key == INDEX:
        outcomes = r["outcomeMeasuresModule"]["outcomeMeasures"]
        data["rates"] = [
            {
                k: o[k]
                for k in ("title", "unitOfMeasure", "timeFrame", "denoms", "classes")
            }
            | {"groups": [{"id": a["id"], "title": a["title"]} for a in o["groups"]]}
            for o in [outcomes[0], outcomes[3]]
        ]
        if not all(
            "randomized set" in o["populationDescription"].casefold()
            for o in [outcomes[0], outcomes[3]]
        ):
            raise ValueError("Wrong rate denominator")
    return data


def read_rates(v):
    out = []
    for measure, title, cl in zip(
        v["rates"],
        [
            "Yearly Event Rate for Composite Endpoint of Stroke/SEE",
            "Bleeding Events (Major and Minor)",
        ],
        ["", "Major bleeds"],
        strict=True,
    ):
        if (
            measure["title"] != title
            or measure["timeFrame"] != "36 months"
            or measure["unitOfMeasure"] != "yearly event rate (percentage)"
        ):
            raise ValueError("Wrong endpoint")
        (d,) = measure["denoms"]
        if d["units"] != "Participants":
            raise ValueError("Wrong population unit")
        groups = {g["id"]: g["title"] for g in measure["groups"]}
        n = {a["groupId"]: int(a["value"]) for a in d["counts"]}
        (obj,) = [c for c in measure["classes"] if c.get("title", "") == cl]
        (cat,) = obj["categories"]
        vals = {a["groupId"]: float(a["value"]) for a in cat["measurements"]}
        if (
            set(groups.values()) != set(TRIALS[INDEX][3])
            or set(groups) != set(n)
            or set(n) != set(vals)
        ):
            raise ValueError("Missing outcome")
        for g, name in groups.items():
            out.append(
                {
                    "registry": INDEX,
                    "arm": name,
                    "randomized": n[g],
                    "outcome": cl or "Stroke or systemic embolism",
                    "annual_percent": vals[g],
                }
            )
    return out


def total(z):
    return sum(z) if None not in z else None


def bounds(z, n):
    return (None, None) if None in z else (max(z), min(n, sum(z)))


def counts(v):
    key = v["id"]
    trial, drug, _, labels = TRIALS[key]
    arms = {x["id"]: x for x in v["groups"]}
    if (
        len(arms) != len(v["groups"])
        or len(arms) != len(labels)
        or {x["title"] for x in arms.values()} != set(labels)
    ):
        raise ValueError("Changed arms")
    if v["other"]:
        raise ValueError("Additional nonserious reports require review")
    site = {i: dict.fromkeys(SITE) for i in arms}
    terms = []
    observed = set()
    for j, e in enumerate(v["serious"]):
        name = e["term"].casefold()
        if name in SITE and name in observed:
            raise ValueError("Ambiguous event term")
        observed.add(name)
        rows = {a["groupId"]: a for a in e["stats"]}
        if len(rows) != len(e["stats"]) or not set(rows) <= set(arms):
            raise ValueError("Unknown group")
        for i, arm in arms.items():
            a = rows.get(i, {})
            n = arm["seriousNumAtRisk"]
            y = a.get("numAffected")
            if (
                n <= 0
                or (a and a["numAtRisk"] != n)
                or (y is not None and not 0 <= y <= n)
            ):
                raise ValueError("Wrong count or denominator")
            if name in SITE:
                site[i][name] = y
            terms.append(
                {
                    "registry": key,
                    "item": j,
                    "term": e["term"],
                    "category": e["organSystem"],
                    "procedure": e["organSystem"].startswith("Surgical"),
                    "assessment": e.get("assessmentType"),
                    "vocabulary": e.get("sourceVocabulary"),
                    "arm": arm["title"],
                    "code": i,
                    "affected": y,
                    "at_risk": n,
                }
            )
    summary = []
    for i, arm in arms.items():
        n = arm["seriousNumAtRisk"]
        y = [site[i][k] for k in SITE]
        lo, hi = bounds(y, n)
        summary.append(
            {
                "registry": key,
                "trial": trial,
                "arm": arm["title"],
                "group": labels[arm["title"]],
                "at_risk": n,
                "hip": y[0],
                "neck": y[1],
                "femur": y[2],
                "three_min": lo,
                "three_max": hi,
            }
        )
    (base,) = [a for a in summary if a["group"] == "control"]
    tx = [a for a in summary if a["group"] != "control"]
    if len(tx) > 1:
        tx.append(
            dict(
                group="combined",
                **{
                    k: total([a[k] for a in tx])
                    for k in [
                        "at_risk",
                        "hip",
                        "neck",
                        "femur",
                        "three_min",
                        "three_max",
                    ]
                },
            )
        )
    compare = []
    for a in tx:
        n, m = a["at_risk"], base["at_risk"]
        for label in ("hip", "neck", "femur"):
            x, y = a[label], base[label]
            if x is None or y is None:
                d, lo, hi = None, None, None
            else:
                d, lo, hi = (r * 1000 for r in interval(x, n, y, m))
            compare.append(
                {
                    "registry": key,
                    "trial": trial,
                    "drug": drug,
                    "group": a["group"],
                    "label": label,
                    "treated": x,
                    "treated_n": n,
                    "warfarin": y,
                    "warfarin_n": m,
                    "difference_per_1000": d,
                    "low": lo,
                    "high": hi,
                }
            )
        if None not in (a["three_min"], base["three_min"]):
            lo = 1000 * (a["three_min"] / n - base["three_max"] / m)
            hi = 1000 * (a["three_max"] / n - base["three_min"] / m)
        else:
            lo, hi = None, None
        compare[-3].update(union_diff_min=lo, union_diff_max=hi)
    return terms, summary, compare


def labs():
    meta = {}

    def fetch(path):
        p = LAB / (path + ".csv")
        meta[path] = sha(p.read_bytes())
        with p.open(encoding="utf-8") as f:
            return [v for v in csv.DictReader(f) if v["key"] == KEY]

    (material,) = fetch("available_peaks/material")
    forms = fetch("active_forms/links")
    if (
        any(
            material[k] != PRECURSOR
            for k in ["expected", "posted", "calculated", "parent", "earlier_parent"]
        )
        or material["decision"] != "consistent"
    ):
        raise ValueError("Changed drug identity")
    if (
        {r["origin"] for r in forms} != {"active", "e-Drug3D"}
        or {r["structure"] for r in forms} != {ACTIVE}
        or {r["match"] for r in forms} != {"no match"}
        or not any(r["form"] == FORM for r in forms)
    ):
        raise ValueError("Product identity")
    picks = fetch("image_counts/picks")
    wells = fetch("individual_wells/open_levels")
    image = fetch("image_counts/linked_levels")
    if (
        len(image) != 6
        or len(wells) != 2
        or not all(v["state"] == "single" for v in wells)
    ):
        raise ValueError("Changed measurements")
    for row in image:
        if int(row["n"]) < 2 or int(row["warning"]) != int(
            float(row["ratio"]) < 0.8 and 2 * int(row["below"]) > int(row["n"])
        ):
            raise ValueError("Count rule")
    return {
        "inputs": meta,
        "label": material["name"],
        "structure": PRECURSOR,
        "converted": ACTIVE,
        "archive": material["pert_id"],
        "old_image_choices": [
            {k: v[k] for k in ["scope", "method", "rank"]} for v in picks
        ],
        "RNA": [
            {k: v[k] for k in ["level", "plates", "direct", "particle", "state"]}
            for v in wells
        ],
        "image": [{k: v[k] for k in ["level", "n", "ratio", "warning"]} for v in image],
    }


def exposure():
    # UK product information 5.1 and 5.2. Units ng/mL = micrograms/L.
    mw = 471.51
    out = []
    for when, values in [("peak", [117, 175, 275]), ("trough", [61, 91, 143])]:
        for label, v in zip(["Q1", "geometric mean", "Q3"], values, strict=True):
            micromolar = v / mw
            a, b = [micromolar * free for free in (0.65, 0.66)]
            out.append(
                {
                    "time": when,
                    "stat": label,
                    "ng_ml": v,
                    "molar_mass": mw,
                    "total_uM": micromolar,
                    "free_lo_uM": a,
                    "free_hi_uM": b,
                    "nominal_1_over_hi": 1 / b,
                    "nominal_10_over_hi": 10 / b,
                    "stabilization_ec50_over_hi": 1.142 / b,
                    "binding_PRKAB1_over_hi": 4.2506 / b,
                    "binding_RELA_over_hi": 7.6329 / b,
                }
            )
    return out


def run(cache, check):
    if cache is not None:
        snapshot = {k: extract(k, (cache / (k + ".json")).read_bytes()) for k in TRIALS}
        emit("registry.json", snapshot, check)
    else:
        snapshot = json.loads((OUT / "registry.json").read_bytes())
    if set(snapshot) != set(TRIALS):
        raise ValueError("Wrong trial set")
    terms, groups, comparisons, meta = [], [], [], []
    for k in TRIALS:
        v = snapshot[k]
        if v["id"] != k:
            raise ValueError("Trial changed")
        a, b, c = counts(v)
        terms += a
        groups += b
        comparisons += c
        meta.append(
            {
                "registry": k,
                "trial": TRIALS[k][0],
                "updated": v["updated"],
                "window": v["frame"],
                "other_threshold": v["threshold"],
                "serious_terms": len(v["serious"]),
                "other_terms": len(v["other"]),
                "sha256": TRIALS[k][2],
                "url": "https://clinicaltrials.gov/api/v2/studies/" + k,
            }
        )
    for fn, x in [
        ("sources.csv", meta),
        ("terms.csv", terms),
        ("groups.csv", groups),
        ("differences.csv", comparisons),
        ("main_outcomes.csv", read_rates(snapshot[INDEX])),
        ("exposure.csv", exposure()),
        ("laboratory.json", labs()),
    ]:
        emit(fn, x, check)
    digest = {
        p.name: sha(p.read_bytes())
        for p in [
            HERE / "ANTICOAGULANTS_PLAN.md",
            LAB / "trial_events/compare.py",
            Path(__file__),
            OUT / "registry.json",
        ]
    }
    emit("inputs.json", digest, check)
    print(len(groups), sum(a["at_risk"] for a in groups), len(terms), len(comparisons))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
