"""Score frozen forecasts and enumerate treatment bounds from published margins."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def load_csv(name):
    with (ROOT / name).open() as stream:
        return list(csv.DictReader(stream))


def possible_differences(cases, unions):
    """All observed rigid-minus-soft risk differences in the named MRI group."""
    differences = []
    for rigid_cases in range(max(0, cases - 14), min(cases, 15) + 1):
        for rigid_unions in range(max(0, unions - 68), min(unions, 69) + 1):
            rigid = rigid_cases + rigid_unions
            soft = cases + unions - rigid
            if rigid and soft:
                differences.append(rigid_cases / rigid - (cases - rigid_cases) / soft)
    return [min(differences), max(differences)]


def assess():
    cohort = load_csv("cohort.csv")
    y = np.concatenate(
        [np.repeat([0, 1], [int(r["union"]), int(r["nonunion"])]) for r in cohort]
    )
    category = np.repeat(
        [r["baseline_t2"] for r in cohort],
        [int(r["union"]) + int(r["nonunion"]) for r in cohort],
    )
    fluid, broad = category == "Fluid", np.isin(category, ["Fluid", "Diffuse low"])
    group = (~fluid).astype(int)
    assert len(y) == 166 and y.sum() == 29
    src = load_csv("development.csv")
    totals = np.array([int(r["total"]) for r in src])
    events = np.array([int(r["nonunion"]) for r in src])
    pooled = events.sum() / totals.sum()
    rates = {
        "pooled": np.repeat(pooled, 2),
        "empirical": events / totals,
        "shrunk": (events + 5 * pooled) / (totals + 5),
    }
    estimates = {}
    for variant in ("primary", "challenger"):
        for step in (750, 1500, 3000):
            for readout in ("hard", "soft"):
                draws = []
                for seed in (22, 251):
                    with np.load(
                        ROOT / "weights" / f"{variant}-{seed}.npz", allow_pickle=False
                    ) as w:
                        risk = w[f"{readout}_{step}"]
                        if step == 3000:
                            samples = w["draws"]
                            check = (
                                (samples > 0).mean(axis=(1, 2))
                                if readout == "hard"
                                else np.clip((samples + 1) / 2, 0, 1).mean(axis=(1, 2))
                            )
                            np.testing.assert_array_equal(check, risk)
                        draws.append(risk.astype(float))
                name = f"{variant}_{readout}_{step}"
                estimates[name] = np.mean(draws, axis=0).tolist()
                if step == 3000:
                    rates[f"{variant}_{readout}"] = np.asarray(estimates[name])

    def detail(mask):
        tp = int(y[mask].sum())
        fp = int(mask.sum()) - tp
        tn = int((1 - y).sum()) - fp
        fn = int(y.sum()) - tp
        return {
            "n": int(mask.sum()),
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "sensitivity": tp / (tp + fn),
            "specificity": tn / (tn + fp),
            "ppv": tp / (tp + fp) if tp + fp else None,
            "npv": tn / (tn + fn) if tn + fn else None,
            "missed_per_100": 100 * fn / len(y),
        }

    masks = {
        "fluid": fluid,
        "broad": broad,
        "everybody": np.ones(len(y), bool),
        "nobody": np.zeros(len(y), bool),
    }
    decisions = {}
    for threshold in (0.1, 0.2, 0.3):
        rules = {**masks, **{k: r[group] >= threshold for k, r in rates.items()}}
        decisions[str(threshold)] = {}
        for k, m in rules.items():
            d = detail(m)
            d["net_benefit"] = (d["tp"] - d["fp"] * threshold / (1 - threshold)) / len(
                y
            )
            decisions[str(threshold)][k] = d
    losses = {k: (r[group] - y) ** 2 for k, r in rates.items()}
    # Resample all model errors on the same people, separately within outcomes.
    rng = np.random.default_rng(20261207)
    nrep = 20000
    counts_by_outcome = [
        (int(fluid[y == k].sum()), int((y == k).sum())) for k in (0, 1)
    ]
    sampled = [rng.binomial(n, a / n, nrep) for a, n in counts_by_outcome]
    uncertainty = {}
    for key in ("pooled", "empirical", "shrunk", "challenger_hard"):
        diff = losses["primary_hard"] - losses[key]
        boot = np.zeros(nrep)
        for k in (0, 1):
            n = counts_by_outcome[k][1]
            boot += (
                sampled[k] * diff[fluid & (y == k)][0]
                + (n - sampled[k]) * diff[(~fluid) & (y == k)][0]
            )
        uncertainty[key] = [
            float(diff.mean()),
            *np.quantile(boot / len(y), [0.025, 0.975]).tolist(),
        ]
    return {
        "step_probabilities": estimates,
        "brier": {k: float(v.mean()) for k, v in losses.items()},
        "primary_brier_minus_reference": uncertainty,
        "policies": decisions,
        "rigid_minus_soft_risk_bounds": {
            name: possible_differences(detail(mask)["tp"], detail(mask)["fp"])
            for name, mask in [("fluid", fluid), ("broad", broad)]
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = json.dumps(assess(), indent=2, sort_keys=True, allow_nan=False) + "\n"
    destination = ROOT / "results.json"
    if args.write:
        destination.write_text(data)
    else:
        assert data == destination.read_text()
    print(
        "Verified forecasts, Brier losses, threshold decisions, bootstrap intervals and bounds."
    )
