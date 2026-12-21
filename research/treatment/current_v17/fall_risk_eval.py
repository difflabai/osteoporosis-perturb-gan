"""Do the same arm choices lead to fewer reports outside CAROLINA?"""

import argparse
import json

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import additional_eval as ev
    import fall_risk_events as records
    from fall_risk_events import HERE, PRIMARY, P, panel, publish, stamp
    from metabolic_math import conditional, holm
require_local(panel, records, ev)
RULES = {
    "CAROLINA": {"discovery"},
    "same two drugs": {"repeat"},
    "all other masked": {"other", "repeat"},
    "all masked": {"other", "repeat", "discovery"},
    "open": {"open"},
}
FILES = ["estimates.csv", "checks.csv", "methods.csv", "omit.csv", "decisions.csv"]
LOCK = P / "evaluation.json"


def estimate(t):
    if t.trial.duplicated().any() or t.term.nunique() > 1 or t.severity.nunique() > 1:
        raise ValueError("Do not pool terms or periods")
    # Different members of one class. Preserve each randomized trial.
    return ev.stats(t.assign(against="comparator class"))


def reverse_if_needed(t):
    if not ((t.preferred == t.drug) | (t.preferred == t.against)).all():
        raise ValueError("Missing order")
    rev = t.preferred.eq(t.against)
    out = t.copy()
    for a, b in [("a", "b"), ("n", "m"), ("drug", "against")]:
        out.loc[rev, a] = t.loc[rev, b]
        out.loc[rev, b] = t.loc[rev, a]
    return out


def results(v, c):
    effects = []
    omit = []
    choices = []
    methods = []
    for (severity, term), q in v.groupby(["severity", "term"]):
        if len(q) != 15:
            raise ValueError("Incomplete comparison")
        key = {"term": term, "severity": severity}
        for which, types in RULES.items():
            x = q[q.series.isin(types)]
            if (which == "open") != (term == "Severe Hypoglycemia"):
                continue
            main = (
                severity == "serious"
                and term in PRIMARY
                and which in ("same two drugs", "all other masked")
            )
            tests = estimate(x)
            repeated = False
            if main:
                signed = []
                for trial in x.trial:
                    y = estimate(x[x.trial != trial])
                    signed.append(y["direction"] == -1)
                    omit.append(dict(**key, population=which, removed=trial, **y))
                repeated = all(signed)
            effects.append(
                dict(**key, population=which, primary=main, stable=repeated, **tests)
            )
            if which != "all other masked" or term not in PRIMARY:
                continue
            for k in panel.METHODS:
                z = x.merge(
                    c[c.method.eq(k)][["trial", "preferred"]],
                    on="trial",
                    how="left",
                    validate="one_to_one",
                )
                oriented = reverse_if_needed(z)
                methods.append(
                    dict(
                        **key,
                        method=k,
                        clinical_choices=int((z.preferred == z.drug).sum()),
                        **estimate(oriented),
                    )
                )
                for r in oriented.itertuples():
                    a = ev.row(r)
                    choice = conditional([a] if a else [])
                    choices.append(
                        dict(
                            **key,
                            method=k,
                            trial=r.trial,
                            selected=r.drug,
                            other=r.against,
                            status=r.status,
                            a=r.a,
                            n=r.n,
                            b=r.b,
                            m=r.m,
                            **choice,
                        )
                    )
    report = pd.DataFrame(effects)
    primary = report[report.primary].copy()
    if len(primary) != 6:
        raise ValueError("Incomplete family")
    primary["holm"] = holm(primary.p)
    primary["supported"] = (
        (primary.favor >= 2)
        & (primary.holm < 0.05)
        & (primary.high < 1)
        & primary.stable
    )
    return (
        report,
        primary,
        pd.DataFrame(methods),
        pd.DataFrame(omit),
        pd.DataFrame(choices),
    )


def receipt():
    files = [
        records.LOCK,
        panel.LOCK,
        HERE / "fall_risk_eval.py",
        HERE / "metabolic_math.py",
        HERE / "additional_eval.py",
        *[P / k for k in FILES],
    ]
    return {str(p.relative_to(HERE)): stamp(p) for p in files}


def frozen():
    if json.loads(LOCK.read_text()) != receipt():
        raise ValueError("Changed evaluation")
    return [pd.read_csv(P / k, float_precision="round_trip") for k in FILES]


def run(check):
    v = records.frozen()
    c = panel.frozen()[1]
    for n, t in zip(FILES, results(v, c), strict=True):
        publish(P / n, t, check)
    publish(LOCK, receipt(), check)
    f = frozen()[1]
    print(
        f[
            [
                "term",
                "population",
                "complete",
                "a",
                "n",
                "b",
                "m",
                "estimate",
                "low",
                "high",
                "holm",
                "supported",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
