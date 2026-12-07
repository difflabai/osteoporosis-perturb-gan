"""Compare critical registered trial fields with the dated extract beside this script."""

import argparse
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def extract(study):
    protocol = study["protocolSection"]
    status = protocol["statusModule"]
    trial_id = protocol["identificationModule"]["nctId"]
    record = {
        "trial_id": trial_id,
        "registry_updated": status["lastUpdatePostDateStruct"]["date"],
        "trial_status": status["overallStatus"],
        "registered_enrollment": protocol["designModule"]["enrollmentInfo"],
        "registered_primary_completion": status["primaryCompletionDateStruct"],
        "randomized": protocol["designModule"]["designInfo"]["allocation"]
        == "RANDOMIZED",
        "arms": [
            arm["label"] for arm in protocol["armsInterventionsModule"]["armGroups"]
        ],
        "primary_endpoints": [
            {k: item[k] for k in ("measure", "timeFrame")}
            for item in protocol["outcomesModule"]["primaryOutcomes"]
        ],
        "has_posted_results": study["hasResults"],
    }
    if trial_id == "NCT01709110":
        results = study["resultsSection"]
        title = "Proportion of Participants With Pooled Clinical Vertebral and Non-Vertebral Fragility Fractures"
        measure = next(
            m
            for m in results["outcomeMeasuresModule"]["outcomeMeasures"]
            if m["title"] == title
        )
        groups = {g["id"]: g["title"] for g in measure["groups"]}
        counts = measure["classes"][0]["categories"][0]["measurements"]
        totals = measure["denoms"][0]["counts"]
        analysis = next(
            a
            for a in measure["analyses"]
            if a["paramType"] == "Stratified Hazard Ratio (HR)"
        )
        record["clinical_fracture"] = {
            "endpoint": title,
            "role": measure["type"],
            "period": measure["timeFrame"],
            "affected": {groups[c["groupId"]]: int(c["value"]) for c in counts},
            "evaluated": {groups[c["groupId"]]: int(c["value"]) for c in totals},
            "stratified_hr": float(analysis["paramValue"]),
            "two_sided_ci_percent": float(analysis["ciPctValue"]),
            "ci": [float(analysis["ciLowerLimit"]), float(analysis["ciUpperLimit"])],
        }
        record["serious_adverse_events"] = {
            g["title"]: {
                "affected": g["seriousNumAffected"],
                "at_risk": g["seriousNumAtRisk"],
            }
            for g in results["adverseEventsModule"]["eventGroups"]
        }
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry-file",
        type=Path,
        help="Read a ClinicalTrials.gov v2 response from disk",
    )
    args = parser.parse_args()
    saved = json.loads((ROOT / "registry.json").read_text())
    if args.registry_file:
        study = json.loads(args.registry_file.read_text())
    else:
        url = "https://clinicaltrials.gov/api/v2/studies/" + saved["trial_id"]
        with urlopen(url, timeout=30) as response:
            study = json.load(response)
    if extract(study) != saved:
        raise SystemExit(
            "Registry differs from the archived extract. Review the dated record and any newly posted outcomes."
        )
    print("Registered trial fields match the dated extract.")
