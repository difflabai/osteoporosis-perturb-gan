"""Freeze the probabilities with only the FAB placebo distributions and weights."""

import argparse
import hashlib

import numpy as np
from study import ROOT, load, record, states


def conditional(p):
    return {"below_three": 0.0, "three_or_more": float(p)}


def forecast():
    visits = load("placebo.json")["visits"]
    all_counts = {}
    for variant in ["primary", "challenger"]:
        seeds = []
        for seed in [22, 251]:
            with np.load(
                ROOT / "weights" / f"{variant}-{seed}.npz", allow_pickle=False
            ) as archive:
                if (
                    str(archive["training_input_sha256"])
                    != hashlib.sha256((ROOT / "placebo.json").read_bytes()).hexdigest()
                ):
                    raise ValueError("Training file differs")
                draws = archive["draws"]
                if draws.shape != (3, 4096, 1) or not np.isfinite(draws).all():
                    raise ValueError("Invalid draws")
                seeds.append(
                    [
                        np.bincount(
                            np.digitize(v.ravel(), [-0.5, 0.5]), minlength=3
                        ).tolist()
                        for v in draws
                    ]
                )
        all_counts[variant] = seeds
    result = {}
    for i, v in enumerate(visits):
        low, partial, full = states(v)
        high = partial + full
        n = low + high
        p = full / n
        rates = {
            "empirical_conditional": conditional(full / high),
            "jeffreys": conditional((full + 0.5) / (high + 1)),
            "overall": {"below_three": p, "three_or_more": p},
            "bridging_alone": conditional(1),
        }
        marginals = {"empirical": {"three_or_more": high / n, "full": p}}
        for variant, seeds in all_counts.items():
            draws = np.sum([s[i] for s in seeds], axis=0)
            h = int(draws[1:].sum())
            rates[variant] = conditional(draws[2] / h if h else full / high)
            marginals[variant] = {
                "three_or_more": h / 8192,
                "full": float(draws[2] / 8192),
            }
        result[str(v["week"])] = {"conditional_union": rates, "marginal": marginals}
    result["4"] = {
        "conditional_union": {
            m: {
                k: (v + result["6"]["conditional_union"][m][k]) / 2
                for k, v in predictions.items()
            }
            for m, predictions in result["2"]["conditional_union"].items()
        }
    }
    return {"by_week": result, "draw_state_counts_by_seed": all_counts}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("forecasts.json", forecast(), p.parse_args().write)
