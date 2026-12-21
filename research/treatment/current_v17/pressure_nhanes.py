"""Single-ingredient exposure and measured femoral neck density in NHANES."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

from iteration_scope import local_imports

with local_imports():
    from pressure_survey import BLOCK, COMPARATORS, DRUGS, count, rank, survey_imports

with survey_imports("bone_exposure", "survey_exams"):
    import compare
    import exams
    from survey import ACE, ARBS, COMEDS, CYCLES, read

if (
    exams.STUDY != "osteo"
    or compare.HERE != rank.HERE.parent / "bone_exposure"
    or CYCLES != "DEFHJ"
):
    raise ValueError("Wrong study")


def exposure(records):
    r = records.dropna(subset=["RXDDRUG"]).copy()
    names = r.RXDDRUG.str.strip().str.lower()
    ingredients = names.str.split(r"\s*(?:;|/| and |-)+\s*", regex=True).explode()
    counts = ingredients.isin(BLOCK).groupby(level=0).sum()
    take = (
        names.isin(DRUGS)
        & r.RXDDAYS.between(365, 77776)
        & (r.index.map(counts).to_numpy() == 1)
    )
    a = r[take].copy()
    if not a.index.is_unique:
        raise ValueError("Multiple products")
    a["drug"] = names[take]
    remaining = ingredients.mask(ingredients.isin(BLOCK)).str.upper()
    classes = {name: set(text.split("|")) for name, text in COMEDS.items()}
    classes.update(ace=ACE, arb=ARBS)
    for name, members in classes.items():
        a[name] = (
            remaining.isin(members).groupby(level=0).any().reindex(a.index).astype(int)
        )
    a["log_days"] = np.log(a.RXDDAYS)
    a["rx_count"] = a.RXDCOUNT
    return a[["drug", "RXDDAYS", "log_days", "rx_count", *classes]]


# The original bone_exposure/survey.py is hash-locked. Follow its exam and
# covariate definitions, carrying the raw design identifiers for exams.design.
def get_cohort(cache):
    rows = []
    designs = []
    for cycle in CYCLES:
        pop = read(cache, "DEMO", cycle)
        pop = pop.loc[pop.WTMEC2YR > 0].copy()
        pop["weight"] = pop.WTMEC2YR / len(CYCLES)
        pop["cycle"] = cycle
        designs.append(pop[exams.CLUSTER].drop_duplicates())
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
    sampling = pd.concat(designs, ignore_index=True)
    if (
        sampling.duplicated(exams.CLUSTER).any()
        or sampling.groupby(exams.STRATA).size().min() < 2
    ):
        raise ValueError("Missing clusters")
    return cohort, sampling


def encode(v):
    enc = compare.encoder()
    features = enc.fit_transform(v)
    raw = pd.DataFrame(
        features, columns=enc.get_feature_names_out(), index=v.index
    ).astype(float)
    raw[["arb", "ace"]] = v[["arb", "ace"]].astype(float)
    if (
        not np.isfinite(raw.to_numpy()).all()
        or not raw.columns.is_unique
        or any(k in raw for k in ["drug", "BMD", "DXXNKBMD"])
    ):
        raise ValueError("Invalid adjustment")
    return raw.loc[:, raw.std(ddof=0) > 1.0e-9]


def compare_drugs(cohort, design, alt, mode):
    if alt not in COMPARATORS or mode not in ["main", "women", "three years"]:
        raise ValueError("Unregistered comparison")
    v = cohort[cohort.drug.isin([rank.HCT, alt])]
    if mode == "women":
        v = v[v.female.eq(1)]
    if mode == "three years":
        v = v[v.RXDDAYS.ge(1095)]
    n = [v.drug.eq(k).sum() for k in [rank.HCT, alt]]
    u = v[v.BMD.notna()]
    sizes = [u.drug.eq(k).sum() for k in [rank.HCT, alt]]
    r = {
        "kind": "NHANES",
        "first": rank.HCT,
        "second": alt,
        "check": mode,
        "first_start": count(n[0]),
        "second_start": count(n[1]),
        "first_n": count(sizes[0]),
        "second_n": count(sizes[1]),
    }
    main = mode == "main"
    nmin, psumin, effmin, dfmin, limit = (
        (80, 12, 45, 12, 0.1) if main else (40, 8, 25, 8, 0.15)
    )
    if main and min(n) < 100:
        return dict(**r, decision="few users")
    if min(sizes) < nmin:
        return dict(**r, decision="few people")
    psu = [u[u.drug.eq(k)].groupby(exams.CLUSTER).ngroups for k in [rank.HCT, alt]]
    df = exams.design(u, design)
    if min(psu) < psumin or df < dfmin:
        return dict(**r, decision="few clusters")
    raw = encode(u)
    x = exams.standard(raw)
    a = u.drug.eq(rank.HCT).to_numpy(int)
    fit = exams.score_fit(x, a, u.weight.to_numpy())
    w, p = fit[:2]
    ow = w * np.where(a, 1 - p, p)
    eff = [exams.effective(ow[a == k]) for k in [1, 0]]
    b = exams.balance(raw, a, w, ow)
    r.update(
        df=df,
        first_clusters=psu[0],
        second_clusters=psu[1],
        first_effective=eff[0],
        second_effective=eff[1],
        before=b.before.max(),
        after=b.after.max(),
        worst=b.loc[b.after.idxmax(), "factor"],
    )
    if min(eff) < effmin:
        return dict(**r, decision="little overlap")
    if b.after.max() > limit:
        return dict(**r, decision="groups differ")
    y = u.BMD.to_numpy(float)
    if not np.isfinite(y).all() or y.min() <= 0:
        raise ValueError("Invalid scan")
    mt, mr, contrib = exams.linearize(x, a, y, fit)
    df, se = exams.design(u, design, contrib)
    if not np.isfinite(se) or se <= 0:
        raise ValueError("Invalid uncertainty")
    diff = mt - mr
    margin = student.ppf(0.975, df) * se
    unadjusted = np.average(y[a == 1], weights=w[a == 1]) - np.average(
        y[a == 0], weights=w[a == 0]
    )
    return dict(
        **r,
        first_density=mt,
        second_density=mr,
        unadjusted=unadjusted,
        difference=diff,
        low=diff - margin,
        high=diff + margin,
        se=se,
        p=2 * student.sf(abs(diff / se), df),
        decision="comparable",
    )


def run(cache, check):
    rank.frozen()
    v, design = get_cohort(cache)
    q = pd.DataFrame(
        [
            compare_drugs(v, design, k, mode)
            for k in COMPARATORS
            for mode in ["main", "women", "three years"]
        ]
    )
    rank.publish(rank.P / "density.csv", q, check)
    print(
        q[["second", "check", "first_n", "second_n", "decision"]].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
