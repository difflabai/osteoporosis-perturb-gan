"""Recover the 1998 pilot's 60-day outcome counts from the investigators' abstract."""

import argparse
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from study import save

URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=9661685&retmode=xml"


def count_and_denominator(text, start, name):
    line = text.split(start)[1].split("group.")[0]
    k, p = re.search(
        r"(\d+) \(([\d.]+)%\) (?:of|in) the " + name + " transfusion group",
        line + "group",
    ).groups()
    k, p = int(k), float(p)
    (n,) = [i for i in range(max(k, 1), 85) if abs(100 * k / i - p) < 0.05000001]
    return k, n


def pilot(cache=None):
    if cache:
        data = (cache / "pilot.xml").read_bytes()
    else:
        response = requests.get(URL, timeout=40)
        response.raise_for_status()
        data = response.content
    doc = BeautifulSoup(data, "xml")
    text = " ".join(x.get_text(" ", strip=True) for x in doc.find_all("AbstractText"))
    if "Among 84 eligible patients enrolled" not in text:
        raise ValueError("Pilot cohort size changed")
    out = {}
    for arm, name in [("liberal", "threshold"), ("restrictive", "symptomatic")]:
        composite, n = count_and_denominator(text, "At 60 days,", name)
        dead, randomized = count_and_denominator(
            text, "Death occurred by 60 days", name
        )
        out[arm] = {
            "randomized": randomized,
            "walking": n - composite,
            "dependent": composite - dead,
            "dead": dead,
            "walking_missing": randomized - n,
        }
    if sum(r["randomized"] for r in out.values()) != 84:
        raise ValueError("Randomized counts disagree")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save("pilot", pilot(a.cache), a.write)
