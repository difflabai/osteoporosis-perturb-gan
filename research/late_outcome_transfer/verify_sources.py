"""Verify the registered numeric inputs against the public primary tables."""

import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent


def passages(pmc):
    url = f"https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmc}/unicode"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()[0]["documents"][0]["passages"]


def verify(early, followup):
    url = "https://clinicaltrials.gov/api/v2/studies/NCT01343004"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    outcomes = response.json()["resultsSection"]["outcomeMeasuresModule"][
        "outcomeMeasures"
    ]
    trial = next(
        m
        for m in outcomes
        if m["title"]
        == "Number of Participants With New Vertebral Fractures at 18 Months"
    )
    ids = {g["id"]: g["title"].lower() for g in trial["groups"]}
    numerators = {
        ids[v["groupId"]]: int(v["value"])
        for v in trial["classes"][0]["categories"][0]["measurements"]
    }
    denominators = {
        ids[v["groupId"]]: int(v["value"]) for v in trial["denoms"][0]["counts"]
    }
    for arm, events, n in early["arms"]:
        group = next(g for g in numerators if arm in g)
        if (numerators[group], denominators[group]) != (events, n):
            raise ValueError(f"Earlier fracture counts differ for {arm}")
    text = next(
        r["text"]
        for r in passages("PMC6097601")
        if "from ACTIVExtend baseline to end of study" in r.get("text", "")
        and "exploratory analysis" in r.get("text", "")
    )
    for arm, label in (("abaloparatide", "ABL/ALN"), ("placebo", "PBO/ALN")):
        expected = f"{label} group [n = {followup['reported_cases'][arm]} ({followup['arms'][arm]:.2f}%)]"
        if expected not in text:
            raise ValueError(f"Extension-only fracture outcomes differ for {arm}")


if __name__ == "__main__":
    verify(
        json.loads((ROOT / "early.json").read_text()),
        json.loads((ROOT / "followup.json").read_text()),
    )
    print("Trial inputs match the public sources")
