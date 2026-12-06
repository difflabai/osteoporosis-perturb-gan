"""Locate the measured osteosarcoma doses around the human bone culture exposure."""

import json

import pandas as pd
from prepare import ROOT

human = json.loads((ROOT.parent / "assay_exposure/measurements.json").read_text())
m = json.loads((ROOT / "clinical_source.json").read_text())
curves = (
    pd.read_csv(ROOT / "case_curves.csv")
    .query("name == 'alpelisib'")
    .set_index("dose_uM")
)
free = (human["plasma_cmax_ng_ml"] / human["molecular_weight_g_mol"]) * (
    1 - human["bound_fraction"]
)
dose = human["dentine_uM"]
brackets = [
    curves.index[curves.index <= dose].max(),
    curves.index[curves.index >= dose].min(),
]
result = {
    "human_dentine_nominal_uM": dose,
    "estimated_unbound_plasma_peak_uM": free,
    "dentine_to_estimated_unbound_peak": dose / free,
    "osteoclast_formation_inhibition_to_estimated_unbound_peak": m[
        "complete_osteoclast_formation_inhibition_uM"
    ]
    / free,
    "dentine_difference_percentage_points": human["treated_area_percent"]
    - human["control_area_percent"],
    "sarcoma_bracketing_doses_uM": brackets,
    "sarcoma_bracketing_abundance_fraction": [
        2 ** curves.at[d, "observed"] for d in brackets
    ],
}
(ROOT / "clinical.json").write_text(json.dumps(result, indent=2) + "\n")
