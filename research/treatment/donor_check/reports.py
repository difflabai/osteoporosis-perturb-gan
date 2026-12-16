"""Audit serious fracture reports without treating injury categories as fractures."""

import argparse
import hashlib
import json
import math
import re
from statistics import NormalDist

import pandas as pd

from donor_io import CACHE, read, save

BONE = "NCT06359353"
LARGE = "NCT02344290"
PLACEBO = {LARGE, "NCT02290106"}
EXT = {"NCT00344175": "NCT00309738", "NCT00344370": "NCT00309751"}
ACTIVES = {
    "NCT00249249",
    "NCT00257686",
    "NCT00309738",
    "NCT00309751",
    "NCT00309777",
    "NCT00889226",
    "NCT01256476",
    "NCT01301066",
    "NCT01660191",
    "NCT01710007",
}
OTHER = {
    "NCT03070223": "REPRIEVE substudy",
    "NCT00548145": "other lipid treatment",
    "NCT00723398": "no assigned pitavastatin",
    "NCT01890967": "other randomized therapy",
    "NCT02107898": "other randomized therapy",
    BONE: "single group without results",
}
PATTERN = r"fractur|broken (?:bone|hip|spine|arm|wrist|leg)|vertebral (?:compression|collapse)|osteoporo|osteopen|bone (?:mineral|density|mass)"


def scope(n, design):
    if n in OTHER:
        return OTHER[n]
    if n in EXT:
        return "extension of " + EXT[n]
    if n in ACTIVES | PLACEBO:
        if (
            design.get("allocation") != "RANDOMIZED"
            or design.get("interventionModel") != "PARALLEL"
        ):
            raise ValueError("design")
        return "another statin" if n in ACTIVES else "placebo"
    if design.get("interventionModel") == "CROSSOVER":
        return "crossover"
    if design.get("allocation") == "RANDOMIZED":
        raise ValueError(n)
    return "not randomized"


def section(n, j):
    p = j["protocolSection"]
    if p["identificationModule"]["nctId"] != n:
        raise ValueError(n)
    d = p["designModule"]
    status = p["statusModule"]
    reason = scope(n, d["designInfo"])
    v = j.get("resultsSection", {})
    outcomes = v.get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
    ev = v.get("adverseEventsModule", {})
    groups = {a["id"]: a for a in ev.get("eventGroups", [])}
    terms = []
    for k in ["serious", "other"]:
        for a in ev.get(k + "Events", []):
            if not re.search(PATTERN, a["term"], re.IGNORECASE):
                continue
            for b in a["stats"]:
                g = groups[b["groupId"]]
                if not (0 <= b["numAffected"] <= b["numAtRisk"]):
                    raise ValueError("counts")
                t = a["term"]
                role = "other"
                if n in ACTIVES | PLACEBO | set(EXT):
                    if re.match("pitavastatin|1PC002", g["title"], re.IGNORECASE):
                        role = "pitavastatin"
                    else:
                        role = "comparator"
                terms.append(
                    {
                        "trial": n,
                        "comparison": reason,
                        "category": k,
                        "term": t,
                        "system": a.get("organSystem"),
                        "fracture": bool(re.search("fractur", t, re.IGNORECASE)),
                        "mixed": "dislocation" in t.lower(),
                        "trauma": bool(
                            re.search(
                                "trauma|skull|facial|complication", t, re.IGNORECASE
                            )
                        ),
                        "role": role,
                        "arm": g["title"],
                        "group": g["id"],
                        "people": b["numAffected"],
                        "denominator": b["numAtRisk"],
                    }
                )
    study = {
        "trial": n,
        "comparison": reason,
        "status": status["overallStatus"],
        "date": status["lastUpdatePostDateStruct"]["date"],
        "randomized": d["designInfo"].get("allocation") == "RANDOMIZED",
        "enrolled": d["enrollmentInfo"]["count"],
        "results": bool(v),
        "recorded_outcomes": len(outcomes),
        "bone_titles": " | ".join(
            t["title"]
            for t in outcomes
            if re.search(PATTERN, t["title"], re.IGNORECASE)
        ),
        "study_window": outcomes[0].get("timeFrame") if outcomes else None,
        "ae_window": ev.get("timeFrame"),
        "threshold": ev.get("frequencyThreshold"),
        "arms": " | ".join(x["title"] for x in groups.values()),
        "serious_labels": len(ev.get("seriousEvents", [])),
        "other_labels": len(ev.get("otherEvents", [])),
        "fracture_labels": len(
            {(a["category"], a["term"]) for a in terms if a["fracture"]}
        ),
        "url": "https://clinicaltrials.gov/study/" + n + ("?tab=results" if v else ""),
    }
    return study, terms


def extract(check):
    summaries = []
    terms = []
    hashes = []
    extras = []
    for trial in [*read("trials_to_check.csv").trial, BONE]:
        f = CACHE / "pitStudy" / (trial + ".json")
        j = json.loads(f.read_text())
        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        info, data = section(trial, j)
        hashes.append({"trial": trial, "sha256": digest})
        summaries.append(info)
        terms.extend(data)
        if trial not in {"NCT03070223", "NCT00548145"}:
            continue
        v = j["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
        for m in v:
            if not re.search("Gait Speed|Grip Strength|ADAS", m["title"]):
                continue
            counts = {a["groupId"]: a["value"] for a in m["denoms"][0]["counts"]}
            names = {a["id"]: a["title"] for a in m["groups"]}
            for c in m.get("classes", []):
                for b in c["categories"][0]["measurements"]:
                    extras.append(
                        {
                            "trial": trial,
                            "measure": m["title"],
                            "unit": m.get("unitOfMeasure"),
                            "period": c.get("title", m["timeFrame"]),
                            "arm": names[b["groupId"]],
                            "n": counts[b["groupId"]],
                            "mean": b["value"],
                            "sd": b.get("spread"),
                            "low": b.get("lowerLimit"),
                            "high": b.get("upperLimit"),
                            "interaction_p": m.get("analyses", [{}])[0].get("pValue"),
                        }
                    )
    for name, x in [
        ("registry_files", hashes),
        ("registry", summaries),
        ("terms", terms),
        ("other_outcomes", extras),
    ]:
        save(name + ".csv", pd.DataFrame(x), check)


def limits(y, n):
    z = NormalDist().inv_cdf(0.975)
    r = y / n
    center = (r + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(r * (1 - r) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, center - half), min(1.0, center + half)


def difference(x, a, y, b):
    p = x / a
    q = y / b
    l, h = limits(x, a)
    u, v = limits(y, b)
    return tuple(
        1000 * w
        for w in [
            p - q,
            p - q - math.hypot(p - l, v - q),
            p - q + math.hypot(h - p, q - u),
        ]
    )


def bound(g):
    """Bounds on distinct people with a recorded term in each disjoint arm."""
    if g.empty or g.duplicated(["group", "term", "system"]).any():
        raise ValueError("duplicate term or missing arm")
    den = lo = hi = 0
    for arm, t in g.groupby("group"):
        if len(t) != len(g[["term", "system"]].drop_duplicates()):
            raise ValueError("missing term for arm")
        n = int(t.denominator.unique().item())
        den += n
        lo += int(t.people.max())
        hi += min(n, int(t.people.sum()))
    return lo, hi, den


def contrast(g, label):
    if g.category.nunique() != 1 or g.trial.nunique() != 1:
        raise ValueError("mixed studies")
    x, y = g[g.role == "pitavastatin"], g[g.role == "comparator"]
    if set(zip(x.term, x.system)) != set(zip(y.term, y.system)):
        raise ValueError("missing comparison")
    a, b, n = bound(x)
    c, d, m = bound(y)
    lo, low, _ = difference(a, n, d, m)
    hi, _, high = difference(b, n, c, m)
    return {
        "trial": g.trial.iloc[0],
        "comparison": g.comparison.iloc[0],
        "category": g.category.iloc[0],
        "set": label,
        "labels": g.term.nunique(),
        "pit_low": a,
        "pit_high": b,
        "pit_n": n,
        "other_low": c,
        "other_high": d,
        "other_n": m,
        "diff_low": lo,
        "diff_high": hi,
        "outer_low": low,
        "outer_high": high,
        "terms": " | ".join(g.term.unique()),
    }


def review(check):
    r = read("registry.csv")
    t = read("terms.csv")
    if len(r) != 32 or r.bone_titles.notna().any():
        raise ValueError("inspect recorded bone outcomes first")
    f = t[t.fracture & t.trial.isin(ACTIVES | PLACEBO | set(EXT))]
    rows = []
    for (trial, _), g in f.groupby(["trial", "category"]):
        for term, a in g.groupby("term"):
            rows.append(contrast(a, term))
        if trial == LARGE:
            rows.append(
                contrast(g, "any listed category including injury and complications")
            )
            rows.append(
                contrast(
                    g[~g.trauma], "excluding trauma, skull, face and complications"
                )
            )
            rows.append(
                contrast(
                    g[g.term.str.match("Limb|Pelvic|Spinal")],
                    "limb, pelvis or spine, including dislocations",
                )
            )
    out = pd.DataFrame(rows)
    save("serious.csv", out, check)
    print(
        out[
            [
                "trial",
                "pit_low",
                "pit_high",
                "other_low",
                "other_high",
                "diff_low",
                "diff_high",
                "outer_low",
                "outer_high",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--prepare", action="store_true")
    a = ap.parse_args()
    if a.prepare:
        extract(not a.write)
    review(not a.write)
