"""Put forecasts in patient units using the measured control risk for context only."""

import argparse
from math import exp
from pathlib import Path

from iteration_scope import local_imports, require_local

with local_imports():
    import outside_design as des
    import outside_join as join
    from outside_search import OUT, rows, save
require_local(des, join)
TRIAL = "NCT00089674"


def expected(log_benefit, rate):
    if not 0 < rate < 1:
        raise ValueError("A measured control risk is required")
    odds = exp(-log_benefit) * rate / (1 - rate)
    return odds / (1 + odds)


def table():
    [t] = rows(OUT / "graded.csv")
    [v] = rows(OUT / "observations.csv")
    [x] = rows(OUT / "predictors.csv")
    if (
        {r["trial"] for r in (t, v, x)} != {TRIAL}
        or t["scope"] != "denosumab"
        or t["within"] != "False"
    ):
        raise ValueError("Wrong held-out test")
    rate = float(v["right_value"]) / int(v["right_n"])
    events = {
        r["title"]: r for r in rows(OUT / "events.csv") if r["measure"] == "serious"
    }
    flow = {
        (r["title"], r["measure"]): int(r["people"]) for r in rows(OUT / "flow.csv")
    }
    a, b = v["left"], v["right"]
    details = []

    def summary(outcome, role, p, n, q, m):
        p, n, q, m = map(int, (p, n, q, m))
        details.append(
            dict(
                trial=TRIAL,
                measure=outcome,
                analysis=role,
                treated=p,
                n=n,
                control=q,
                n0=m,
                left_per100=p * 100 / n,
                right_per100=q * 100 / m,
                **join.risks(p, n, q, m),
            )
        )

    summary(
        "New spine fracture",
        "Any eligible follow-up X-ray",
        float(v["left_value"]),
        v["left_n"],
        float(v["right_value"]),
        v["right_n"],
    )
    summary(
        "Serious event",
        "Safety by exposure",
        events[a]["people"],
        events[a]["n"],
        events[b]["people"],
        events[b]["n"],
    )
    for measure in ["NOT COMPLETED", "Adverse Event", "Death"]:
        summary(
            measure,
            "Study exits by randomized group",
            flow[a, measure],
            flow[a, "STARTED"],
            flow[b, measure],
            flow[b, "STARTED"],
        )
    estimates = []
    for label, k in [
        ("ParticleGAN", "smooth_3000"),
        ("Similar trials", "local"),
        ("Line through zero", "origin"),
        ("Line on generated data", "smooth_linear_3000"),
        ("No training noise", "plain_3000"),
        ("Shuffled training pairs", "unpaired_3000"),
        ("No change", "zero"),
        ("Observed on denosumab", "y"),
    ]:
        z = float(t[k])
        estimates.append(
            {
                "trial": TRIAL,
                "model": label,
                "odds_ratio": exp(-z),
                "using_control_per100": rate * 100,
                "treated_per100": expected(z, rate) * 100,
            }
        )
    if abs(estimates[-1]["treated_per100"] - details[0]["left_per100"]) > 1e-10:
        raise ValueError("Different fracture probability")
    return estimates, details


def background(folder):
    des.frozen(folder)
    [r] = des.reviewed()
    m = des.study(folder, TRIAL)["resultsSection"]["outcomeMeasuresModule"][
        "outcomeMeasures"
    ][int(r["y_index"]) - 1]
    report = des.selected(m, dict(r, y_effect=1), "y")
    if report["analysis"] != "Odds Ratio (OR)":
        raise ValueError("Wrong sensitivity")
    return [
        {
            "trial": TRIAL,
            "measure": report["analysis"],
            "estimate": report["change"],
            "lower": report["lower"],
            "upper": report["upper"],
            "p": report["p"],
        }
    ]


def run(folder, check):
    a, b = table()
    save(OUT / "translated.csv", a, check)
    save(OUT / "people.csv", b, check)
    if folder:
        save(OUT / "registered.csv", background(folder), check)
    elif not check:
        raise ValueError("Supply registry folder")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
