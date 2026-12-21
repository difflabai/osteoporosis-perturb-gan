"""Summarize the four main survey contrasts, separating missing evidence and harm."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import pressure_trial as trial
    from pressure_survey import COMPARATORS
    from pressure_trial import AML, HCT, HERE, HIP, PRIMARY, P, publish, rank, stamp

require_local(trial, rank)
FILES = ["survey.csv", "decision.json"]
REPORT = P / "evaluation.json"


def surveys(fractures, density):
    results = []
    for table, src, units, direction, count in [
        (fractures, "MEPS", "per 100", -1, 7),
        (density, "NHANES", "g/cm²", 1, 3),
    ]:
        rows = table.loc[table.check.eq("main")].copy()
        if (
            len(table) != 2 * count
            or table.duplicated(["second", "check"]).any()
            or len(rows) != 2
            or set(rows.second) != set(COMPARATORS)
            or set(table["first"]) != {HCT}
            or set(table.kind) != {src}
        ):
            raise ValueError("Survey checks changed")
        for a in rows.itertuples():
            keep = a.decision == "comparable"
            result = {
                "source": src,
                "units": units,
                "second": a.second,
                "n_hctz": a.first_n,
                "n_other": a.second_n,
                "decision": a.decision,
            }
            if keep:
                q = np.array([a.unadjusted, a.low, a.difference, a.high, a.p])
                if not np.isfinite(q).all() or not a.low < a.difference < a.high:
                    raise ValueError("Invalid contrast")
                result.update(
                    raw=a.unadjusted,
                    low=a.low,
                    difference=a.difference,
                    high=a.high,
                    p=a.p,
                    sign=int(np.sign(direction * a.difference)),
                )
            results.append(result)
    out = pd.DataFrame(
        results,
        columns=[
            "source",
            "units",
            "second",
            "n_hctz",
            "n_other",
            "decision",
            "raw",
            "low",
            "difference",
            "high",
            "p",
            "sign",
        ],
    )
    out["holm"] = trial.holm(out.p.fillna(1))
    return out


def decision(terms, bounds, checked, s):
    (primary,) = terms[terms.trial.eq(PRIMARY) & terms.term.eq(HIP)].itertuples()
    grades = trial.outcome(primary)
    sign = 1 if grades[HCT] == "pass" else -1 if grades[AML] == "pass" else 0
    (two,) = bounds[bounds.terms.eq(" + ".join(trial.BOTH))].itertuples()
    consistent = bool(
        sign
        and two.status == "bounded"
        and (two.high_per1000 < 0 if sign > 0 else two.low_per1000 > 0)
    )
    a = s[s.second.eq(AML)]
    if set(a.source) != {"MEPS", "NHANES"}:
        raise ValueError("Missing source")
    support = bool(sign and a.sign.eq(sign).all() and a.holm.lt(0.05).all())
    model = checked.set_index("method", verify_integrity=True)
    better = bool(
        model.loc[rank.MAIN, "outcome"] == "pass"
        and model.loc[rank.PRIOR, "outcome"] == "fail"
        and not model.loc[rank.MAIN, "tie"]
    )
    # A data check cannot clear the independent cardiovascular and renal review.
    return {
        "grades": grades,
        "primary_clear": sign != 0,
        "overlap_consistent": consistent,
        "other_sources_support": support,
        "model_beats_prior": better,
        "needs_harm_review": bool(sign and consistent and support),
    }


def receipt():
    paths = [
        trial.LOCK,
        *[P / v for v in ["fractures.csv", "density.csv", *FILES]],
        *[
            HERE / ("pressure_" + k + ".py")
            for k in ["survey", "meps", "nhanes", "evaluate"]
        ],
    ]
    for folder, files in {
        "daily_function": [
            "files.py",
            "cohorts.py",
            "compare.py",
            "design.json",
            "sources.csv",
        ],
        "follow_up_groups": ["baseline.py", "effects.py", "followup.py"],
        "survey_exams": ["exams.py", "select_users.py", "groups.csv"],
        "bone_exposure": ["modules.json", "survey.py", "compare.py"],
    }.items():
        paths.extend(HERE.parent / folder / v for v in files)
    return {str(f.relative_to(HERE.parents[1])): stamp(f) for f in paths}


def frozen():
    if receipt() != json.loads(REPORT.read_text()):
        raise ValueError("Changed survey evidence")
    return pd.read_csv(P / FILES[0], float_precision="round_trip"), json.loads(
        (P / FILES[1]).read_text()
    )


def run(check):
    _, terms, bounds, checked = trial.frozen()
    s = surveys(
        *[
            pd.read_csv(P / f, float_precision="round_trip")
            for f in ["fractures.csv", "density.csv"]
        ]
    )
    d = decision(terms, bounds, checked, s)
    for name, a in zip(FILES, [s, d], strict=True):
        publish(P / name, a, check)
    publish(REPORT, receipt(), check)
    frozen()
    print(s.to_string(index=False))
    print(d)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
