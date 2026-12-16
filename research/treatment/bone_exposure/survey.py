"""Read pinned public survey modules. Do not write individual records to the repository."""

import hashlib
import io
import json
import warnings
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FILES = json.loads((HERE / "modules.json").read_text())
CYCLES = "DEFHJ"
ARBS = {
    "LOSARTAN",
    "VALSARTAN",
    "IRBESARTAN",
    "CANDESARTAN",
    "TELMISARTAN",
    "AZILSARTAN",
    "OLMESARTAN",
    "EPROSARTAN",
}
ACE = {
    "LISINOPRIL",
    "RAMIPRIL",
    "BENAZEPRIL",
    "CAPTOPRIL",
    "ENALAPRIL",
    "FOSINOPRIL",
    "MOEXIPRIL",
    "PERINDOPRIL",
    "QUINAPRIL",
    "TRANDOLAPRIL",
}
COMEDS = {
    "thiazide": "HYDROCHLOROTHIAZIDE|CHLORTHALIDONE|INDAPAMIDE|METOLAZONE|CHLOROTHIAZIDE",
    "statin": "ATORVASTATIN|FLUVASTATIN|LOVASTATIN|PITAVASTATIN|PRAVASTATIN|ROSUVASTATIN|SIMVASTATIN",
    "steroid": "PREDNISONE|PREDNISOLONE|METHYLPREDNISOLONE|DEXAMETHASONE|HYDROCORTISONE",
    "ccb": "AMLODIPINE|NIFEDIPINE|FELODIPINE|NICARDIPINE|DILTIAZEM|VERAPAMIL|ISRADIPINE|NISOLDIPINE",
    "beta": "METOPROLOL|ATENOLOL|CARVEDILOL|BISOPROLOL|LABETALOL|PROPRANOLOL|NEBIVOLOL|NADOLOL",
    "bone": "ALENDRONATE|ALENDRONIC ACID|RISEDRONATE|IBANDRONATE|ZOLEDRONIC ACID|DENOSUMAB|RALOXIFENE|TERIPARATIDE|CALCITONIN",
}


def read(cache, series, cycle):
    key = series + "_" + cycle
    info = FILES[key]
    path = cache / (key + ".xpt")
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(info["url"], timeout=70) as h:
            data = h.read()
    if len(data) != info["bytes"] or hashlib.sha256(data).hexdigest() != info["sha256"]:
        raise ValueError(f"Unexpected CDC module {key}")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=pd.errors.PerformanceWarning)
        frame = pd.read_sas(io.BytesIO(data), format="xport", encoding="latin-1")
    frame.columns = frame.columns.str.upper()
    return transport_zeros(frame).set_index("SEQN")


def transport_zeros(frame):
    # pandas 1.5.3 can read XPORT zeros as 2**-260, including zero exam weights.
    return frame.replace(2.0**-260, 0.0)


def exposure(records):
    r = records.dropna(subset=["RXDDRUG"]).copy()
    r["RXDDRUG"] = r.RXDDRUG.str.strip().str.upper()
    ingredients = r.RXDDRUG.str.split("; ").explode()
    rai = ingredients.loc[ingredients.isin(ARBS | ACE | {"ALISKIREN"})]
    counts = rai.groupby(level=0).size()
    a = r.loc[r.RXDDRUG.isin(ARBS | {"LISINOPRIL"})].copy()
    a = a.loc[a.index.map(counts).to_numpy() == 1]
    assert a.index.is_unique
    a = a.loc[a.RXDDAYS.between(365, 77776)].copy()
    a["arm"] = a.RXDDRUG.where(a.RXDDRUG.isin(["LOSARTAN", "LISINOPRIL"]), "OTHER_ARB")
    for name, terms in COMEDS.items():
        a[name] = (
            ingredients.isin(terms.split("|"))
            .groupby(level=0)
            .any()
            .reindex(a.index)
            .astype(int)
        )
    a["log_days"] = np.log(a.RXDDAYS)
    a["rx_count"] = a.RXDCOUNT
    return a[["arm", "log_days", "rx_count", *COMEDS]]


def get_cohort(cache):
    rows = []
    designs = []
    for cycle in CYCLES:
        pop = read(cache, "DEMO", cycle)
        pop = pop.loc[pop.WTMEC2YR > 0].copy()
        pop["weight"] = pop.WTMEC2YR / len(CYCLES)
        pop["cycle"] = cycle
        pop["stratum"] = cycle + pop.SDMVSTRA.astype(int).astype(str)
        pop["cluster"] = pop.stratum + "-" + pop.SDMVPSU.astype(int).astype(str)
        designs.append(pop[["cluster", "stratum"]].drop_duplicates())
        pop = pop.loc[pop.RIDAGEYR >= 50]
        pop = pop.join(read(cache, "BPQ", cycle)[["BPQ020"]]).query("BPQ020==1")
        pop = pop.join(
            exposure(read(cache, "RXQ_RX", cycle)), how="inner", validate="one_to_one"
        )
        for module, columns in {
            "BMX": ["BMXBMI", "BMXWT", "BMXHT"],
            "SMQ": ["SMQ020", "SMQ040"],
            "DIQ": ["DIQ010"],
            "MCQ": [
                "MCQ160A",
                "MCQ160B",
                "MCQ160C",
                "MCQ160D",
                "MCQ160E",
                "MCQ160F",
                "MCQ220",
            ],
            "OSQ": ["OSQ010A", "OSQ010B", "OSQ010C", "OSQ060"],
            "BIOPRO": ["LBXSCR"],
            "DXXFEM": ["DXAFMRST", "DXXNKBMD"],
        }.items():
            pop = pop.join(read(cache, module, cycle)[columns], validate="one_to_one")
        pop["age"] = pop.RIDAGEYR.clip(upper=80)
        pop["female"] = (pop.RIAGENDR == 2).astype(int)
        pop["education"] = pop.DMDEDUC2.where(pop.DMDEDUC2.between(1, 5))
        pop["smoke"] = np.select(
            [pop.SMQ020.eq(2), pop.SMQ040.eq(3), pop.SMQ040.isin([1, 2])],
            ["never", "former", "current"],
            "missing",
        )
        pop["BMD"] = pop.DXXNKBMD.where(pop.DXAFMRST.eq(1))
        for q in [
            "DIQ010",
            "MCQ160A",
            "MCQ160B",
            "MCQ160C",
            "MCQ160D",
            "MCQ160E",
            "MCQ160F",
            "MCQ220",
            "OSQ010A",
            "OSQ010B",
            "OSQ010C",
            "OSQ060",
        ]:
            pop[q] = pop[q].map({1: 1.0, 2: 0.0, 3: 0.0})
        rows.append(pop)
    cohort = pd.concat(rows, verify_integrity=True).sort_index()
    sampling = pd.concat(designs).set_index("cluster", verify_integrity=True)
    return cohort, sampling
