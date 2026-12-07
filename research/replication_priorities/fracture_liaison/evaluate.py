"""Score pilot-only forecasts of six-month bisphosphonate use against C-STOP."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import arms, effect, read, table
from regimen_decisions.evaluate import fmt, forecasts


def counts(path):
    return [(int(r["events"]), int(r["total"])) for r in arms(path)]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    source = counts(HERE / "development.csv")
    target = counts(HERE / "validation.csv")
    n_target = sum(n for _, n in target)
    prices = {
        r["trial"]: (
            float(r["case_manager_cad_per_person"]),
            float(r["outreach_cad_per_person"]),
        )
        for r in read(HERE / "service_costs.csv")
    }
    costs = []
    contrast = []
    for name, pair in (("pilot", source), ("C-STOP", target)):
        (e, n), (f, m) = pair
        benefit = e / n - f / m
        lower, upper = effect(e, n, f, m)
        contrast.append([name, e, n, f, m, *map(fmt, (benefit, lower, upper))])
        manager, outreach = prices[name]
        difference = manager - outreach
        if lower <= 0:
            raise ValueError("Cannot form a finite positive cost-per-start interval")
        costs.append(
            [
                name,
                *map(
                    fmt,
                    (
                        difference,
                        difference / benefit,
                        difference / upper,
                        difference / lower,
                    ),
                ),
            ]
        )
    table(
        HERE / "cost_per_start.csv",
        [
            "trial",
            "extra_cad_per_person",
            "cad_per_additional_start",
            "lower_holding_prices_fixed",
            "upper_holding_prices_fixed",
        ],
        costs,
        write,
    )
    table(
        HERE / "observed.csv",
        [
            "trial",
            "case_manager_events",
            "case_manager_n",
            "outreach_events",
            "outreach_n",
            "difference",
            "lower95",
            "upper95",
        ],
        contrast,
        write,
    )
    empir = [e / n for e, n in source]
    models = forecasts(empir, HERE)
    models["pooled pilot rate"] = [
        sum(e for e, _ in source) / sum(n for _, n in source)
    ] * 2
    active, control = [e / n for e, n in target]
    result = []
    for name, (a, c) in models.items():
        loss = (
            sum(
                e * (1 - p) ** 2 + (n - e) * p**2
                for (e, n), p in zip(target, (a, c), strict=True)
            )
            / n_target
        )
        result.append(
            [name, *map(fmt, (a, c, a - c, a - c - (active - control), loss))]
        )
    table(
        HERE / "scores.csv",
        [
            "method",
            "case_manager_forecast",
            "outreach_forecast",
            "uplift",
            "error_in_uplift",
            "brier_per_participant",
        ],
        result,
        write,
    )


if __name__ == "__main__":
    main()
