"""Verify the parent PREVENT CLOT results and record the status of DIRECT."""

import argparse
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
STUDIES = {"prevent": "NCT02984384", "direct": "NCT06937372"}


def load(name, cache):
    study_id = STUDIES[name]
    if cache:
        data = json.loads((cache / f"{name}.json").read_text())
    else:
        with urlopen(
            f"https://clinicaltrials.gov/api/v2/studies/{study_id}", timeout=30
        ) as stream:
            data = json.load(stream)
    assert data["protocolSection"]["identificationModule"]["nctId"] == study_id
    return data


def gather(cache):
    data = load("prevent", cache)
    reported = data["resultsSection"]
    outcomes = {}
    for item in reported["outcomeMeasuresModule"]["outcomeMeasures"]:
        if item["title"] == "Number of Participants With Cause-specific Death":
            continue
        groups = [g["title"] for g in item["groups"]]
        assert "Enoxaparin" in groups[0] and "Aspirin" in groups[1]
        measures = item["classes"][0]["categories"][0]["measurements"]
        counts = item["denoms"][0]["counts"]
        assert [x["groupId"] for x in measures] == [x["groupId"] for x in counts]
        outcomes[item["title"]] = {
            name: [int(event["value"]), int(total["value"])]
            for name, event, total in zip(
                ("lmwh", "aspirin"), measures, counts, strict=True
            )
        }
    assert outcomes["Number of Participants With All-cause Mortality"] == {
        "aspirin": [47, 6101],
        "lmwh": [45, 6110],
    }
    direct = load("direct", cache)
    p = direct["protocolSection"]
    return {
        "prevent": outcomes,
        "direct": {
            "updated": p["statusModule"]["lastUpdatePostDateStruct"]["date"],
            "status": p["statusModule"]["overallStatus"],
            "planned_enrollment": p["designModule"]["enrollmentInfo"],
            "has_posted_results": direct["hasResults"],
            "primary_outcomes_as_registered": p["outcomesModule"]["primaryOutcomes"],
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = json.dumps(gather(args.cache), indent=2, sort_keys=True) + "\n"
    path = ROOT / "registry.json"
    if args.write:
        path.write_text(result)
    else:
        assert path.read_text() == result, (
            "Registry data changed. Review the updated record."
        )
    print("Verified parent trial outcome counts and DIRECT registry snapshot.")
