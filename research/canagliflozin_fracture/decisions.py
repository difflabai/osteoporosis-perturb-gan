"""Contrast randomized outcomes and bound unknown overlap and preference weights in CREDENCE."""

import argparse
import hashlib
import io
import json
from pathlib import Path
from statistics import NormalDist
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
from lxml import etree

from source import fetch, save

LABEL = "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/b9057d3b-b104-4f09-8a61-c61ef9d4a3f3.xml"
REGISTRY = "https://clinicaltrials.gov/api/v2/studies/NCT02065791"


def download(cache, name, url):
    if cache:
        return (cache / name).read_bytes()
    with urlopen(url, timeout=30) as r:
        return r.read()


def clinical(cache):
    label = etree.fromstring(download(cache, "invokana.xml", LABEL))
    out = []
    for table in label.xpath('//*[local-name()="table"]'):
        rows = [
            [" ".join(" ".join(c.itertext()).split()) for c in row]
            for row in table.xpath('.//*[local-name()="tr"]')
        ]
        if not any("340 (15.5)" in r for r in rows):
            continue
        for row in rows:
            if len(row) != 6 or not row[1].startswith(tuple("0123456789")):
                continue
            out.append(
                {
                    "outcome": row[0],
                    "active": int(row[3].split()[0]),
                    "active_n": 2202,
                    "placebo": int(row[1].split()[0]),
                    "placebo_n": 2199,
                    "hr_interval": row[5],
                    "source": "prescribing information",
                }
            )
    assert out[0]["active"] == 245 and out[0]["placebo"] == 340
    for name, a, p, hr in [
        ("First adjudicated fracture", 67, 68, "0.98 (0.70, 1.37)"),
        ("Diabetic ketoacidosis", 11, 1, "10.80 (1.39, 83.65)"),
    ]:
        out.append(
            {
                "outcome": name,
                "active": a,
                "active_n": 2200,
                "placebo": p,
                "placebo_n": 2197,
                "hr_interval": hr,
                "source": "CREDENCE primary report Table 2 or 3",
            }
        )
    post = json.loads(download(cache, "cred.json", REGISTRY))["resultsSection"]
    canonical = json.dumps(post, sort_keys=True, separators=(",", ":")).encode()
    assert (
        hashlib.sha256(canonical).hexdigest()
        == "92248e06d2f14c9406c72ce37502d5ff636be7a222b285ddc6dd145b61a5fc14"
    )
    rates = []
    for m in post["outcomeMeasuresModule"]["outcomeMeasures"]:
        if m["unitOfMeasure"] != "Event rate per 1000 participant-years":
            continue
        ids = {g["id"]: g["title"] for g in m["groups"]}
        vs = {
            ids[v["groupId"]]: float(v["value"])
            for v in m["classes"][0]["categories"][0]["measurements"]
        }
        rates.append(
            {
                "outcome": m["title"],
                "active_per_1000py": vs["Canagliflozin 100 mg"],
                "placebo_per_1000py": vs["Placebo"],
            }
        )
    return out, rates


def wilson(x, n, alpha):
    z = NormalDist().inv_cdf(1 - alpha / 2)
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    d = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - d, c + d


def difference(x, n, y, m, alpha=0.05):
    p, q = x / n, y / m
    l, u = wilson(x, n, alpha)
    lo, hi = wilson(y, m, alpha)
    d = p - q
    return (d, d - np.hypot(p - l, hi - q), d + np.hypot(u - p, q - lo))


def balance(rows):
    primary = rows[0]
    fracture = next(r for r in rows if r["outcome"] == "First adjudicated fracture")
    p, n, a, m = (primary[k] for k in ("placebo", "placebo_n", "active", "active_n"))
    fp, fa = fracture["placebo"], fracture["active"]
    missing_p = n - fracture["placebo_n"]
    missing_a = m - fracture["active_n"]
    # Outcomes collected in randomized participants with and without a first fracture
    # may coincide. The two people per arm outside the safety set have unknown fractures.
    min_diff = difference(p, n, a + fa + missing_a, m)
    max_diff = difference(p + fp + missing_p, n, a, m)
    union = [
        {
            "placebo_min": p,
            "placebo_max": p + fp + missing_p,
            "active_min": a,
            "active_max": a + fa + missing_a,
            "min_benefit": min_diff[0],
            "max_benefit": max_diff[0],
            "outer_low": min_diff[1],
            "outer_high": max_diff[2],
        }
    ]
    benefit, bl, bu = difference(p, n, a, m, 0.025)
    fcentral = fa / fracture["active_n"] - fp / fracture["placebo_n"]
    _, fl, _ = difference(fa, m, fp + missing_p, n, 0.025)
    _, _, fu = difference(fa + missing_a, m, fp, n, 0.025)
    weights = []
    for weight in (0, 0.5, 1, 2, 4, 10):
        weights.append(
            {
                "fracture_weight": weight,
                "point_net": benefit - weight * fcentral,
                "conservative_low": bl - weight * fu,
                "conservative_high": bu - weight * fl,
                "worst_case_break_even_weight": bl / fu,
            }
        )
    return union, weights


def supplementary(cache):
    data = fetch(
        "PMC9168808.1/9998891.f3.docx",
        "15b21ca90227d8bf8aa93599ea7f3f7099900f5a67b983fd8ae79f3a74109ed9",
        cache,
    )
    x = etree.fromstring(ZipFile(io.BytesIO(data)).read("word/document.xml"))
    tb = x.xpath('//*[local-name()="tbl"]')[1]
    sites = []
    for row in tb.xpath('./*[local-name()="tr"]')[1:]:
        fields = [
            "".join(c.xpath('.//*[local-name()="t"]/text()')).strip() for c in row
        ]
        name, a, p, total = [v for v in fields if v]
        sites.append(
            {
                "site": name,
                "active": int(a),
                "placebo": int(p),
                "total": int(total.split()[0]),
            }
        )
    assert sum(r["active"] for r in sites[1:]) == sites[0]["active"] == 67
    assert sum(r["placebo"] for r in sites[1:]) == sites[0]["placebo"] == 68
    return sites


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    rows, rates = clinical(args.cache)
    for r in rows:
        v, l, h = difference(r["active"], r["active_n"], r["placebo"], r["placebo_n"])
        r.update(
            active_minus_placebo_per_1000=v * 1000,
            low_per_1000=l * 1000,
            high_per_1000=h * 1000,
        )
    union, weights = balance(rows)
    for name, data in [
        ("clinical_counts", rows),
        ("clinical_rates", rates),
        ("overlap_bounds", union),
        ("preference_weights", weights),
        ("fracture_sites", supplementary(args.cache)),
    ]:
        save(name + ".csv", data, args.write)
