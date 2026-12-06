"""Trace the candidate to its original screen and published exposure measurements."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    prior = json.loads((ROOT.parent / "candidate_translation/panel.json").read_text())
    catalog = read_csv(REPO / prior["catalog"])
    m = json.loads((ROOT / "measurements.json").read_text())
    (row,) = [r for r in catalog if r["name"] == "alpelisib"]
    contexts = read_csv(REPO / "results/catalog_screen/confirmation_by_context.csv")
    ranks = {
        r["source"] + "/" + r["signature"]: int(float(r["rank"]))
        for r in contexts
        if r["id"] == row["id"]
    }
    if len(ranks) != 4 or max(ranks.values()) != float(row["worst_rank"]):
        raise ValueError("confirmation ranks disagree")
    total_peak = m["plasma_cmax_ng_ml"] / m["molecular_weight_g_mol"]
    estimated_unbound = total_peak * (1 - m["bound_fraction"])
    result = dict(
        candidate=row["name"],
        first_screen_rank=int(row["overall_rank"]),
        confirmation_position=catalog.index(row) + 1,
        confirmation_size=len(catalog),
        context_ranks=ranks,
        qualifies=row["qualifies"] == "True",
        total_peak_uM=total_peak,
        estimated_unbound_peak_uM=estimated_unbound,
        nominal_to_total_peak=m["dentine_uM"] / total_peak,
        nominal_to_estimated_unbound_peak=m["dentine_uM"] / estimated_unbound,
        resorbed_area_difference_pp=m["treated_area_percent"]
        - m["control_area_percent"],
        relative_area_reduction=1
        - m["treated_area_percent"] / m["control_area_percent"],
    )

    (ROOT / "case.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
