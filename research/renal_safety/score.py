"""Check archived draws and score participant-weighted forecasts in external cohorts."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
STEPS = (750, 1500, 3000)


def read(name):
    return json.loads((ROOT / f"{name}.json").read_text())


def predictions(source):
    counts = np.array(read(source)["counts"])
    totals = counts.sum(axis=1, keepdims=True)
    methods = {
        "raw": counts / totals,
        "jeffreys": (counts + 0.5) / (totals + 1.5),
        "pooled": np.tile(counts.sum(axis=0) / counts.sum(), (len(counts), 1)),
    }
    digest = hashlib.sha256((ROOT / f"{source}.json").read_bytes()).hexdigest()
    checkpoints = {}
    for method in ["primary", "challenger"]:
        runs = []
        for seed in (22, 251):
            with np.load(ROOT / "weights" / source / f"{method}-{seed}.npz") as fit:
                draws = fit["draws"]
                if draws.shape != (3, 4096, 1) or str(fit["source_sha256"]) != digest:
                    raise ValueError(f"Unexpected archive {method}-{seed} for {source}")
                if not np.isfinite(draws).all():
                    raise ValueError("Nonfinite sample")
                labels = np.digitize(draws[..., 0], [-0.5, 0.5])
                freqs = np.stack([(labels == i).mean(axis=1) for i in range(3)], axis=1)
                np.testing.assert_array_equal(freqs, fit["rates_3000"])
                runs.append([fit[f"rates_{s}"] for s in STEPS])
        checkpoints[method] = np.mean(runs, axis=0)
        methods[method] = checkpoints[method][-1]
    return methods, checkpoints


def loss_by_state(probs, binary):
    # Binary Brier uses a single event indicator. Multiclass sums over all classes.
    if binary:
        return (probs[:, 1, None] - np.arange(2)) ** 2
    return 1 + np.square(probs).sum(axis=1, keepdims=True) - 2 * probs


def collapse(probs):
    return np.column_stack((probs[:, 0], probs[:, 1:].sum(axis=1)))


def compare(counts, methods, binary=False):
    totals = counts.sum(axis=1)
    size = totals.sum()
    losses = {
        name: loss_by_state(collapse(p) if binary else p, binary)
        for name, p in methods.items()
    }
    results = {}
    for name, loss in losses.items():
        delta = losses["primary"] - loss
        difference = (counts * delta).sum() / size
        centered = delta - ((counts * delta).sum(axis=1) / totals)[:, None]
        # Independent participants within fixed strata, with sample variance correction.
        se = (
            np.sqrt(((counts * centered**2).sum(axis=1) * totals / (totals - 1)).sum())
            / size
        )
        p = methods[name]
        results[name] = {
            "brier": (counts * loss).sum() / size,
            "primary_minus_method_95": [difference - 1.96 * se, difference + 1.96 * se],
            "stratum_below_upper": (1 - p[:, 0]).tolist(),
        }
        if not binary:
            results[name]["stratum_below_seven"] = p[:, 2].tolist()
    return results


def evaluate():
    japan = read("japan")
    j_counts = np.array(japan["counts"])
    shift = np.array(japan["range_8_to_8_5"])
    j_counts[:, 0] -= shift
    j_counts[:, 1] += shift
    block = read("block")
    b_counts = np.column_stack(
        (np.subtract(block["total"], block["below_8"]), block["below_8"])
    )
    output = {}
    for source, target, counts, binary in [
        ("taiwan", "japan", j_counts, False),
        ("japan", "block", b_counts, True),
    ]:
        methods, checkpoints = predictions(source)
        scores = compare(counts, methods, binary)
        curves = {}
        for name, curve in checkpoints.items():
            curves[name] = [
                (counts * loss_by_state(collapse(p) if binary else p, binary)).sum()
                / counts.sum()
                for p in curve
            ]
        output[target] = {
            "observed_counts": counts.tolist(),
            "scores": scores,
            "checkpoint_brier": curves,
        }
        if not binary:
            primary = scores["primary"]
            raw = scores["raw"]
            observed = counts[-1] / counts[-1].sum()
            passes = all(
                primary["brier"] + 0.005 <= v["brier"]
                for k, v in scores.items()
                if k != "primary"
            )
            for key, risk in [
                ("stratum_below_upper", 1 - observed[0]),
                ("stratum_below_seven", observed[2]),
            ]:
                passes &= abs(primary[key][-1] - risk) <= abs(raw[key][-1] - risk)
            output[target]["advance_primary"] = bool(passes)
        else:
            output["preferred_first_dose"] = {
                k: p[-1].tolist() for k, p in methods.items()
            }
    return output


FUTURE_DEFINITION = {
    "trial": "NCT05096195",
    "population": "maintenance_hemodialysis_denosumab_treated",
    "dose_number": 1,
    "window_days": 49,
    "measure": "albumin_corrected_calcium_nadir",
    "unit": "mg/dL",
    "thresholds": [8.0, 7.0],
}


def score_future(path):
    report = json.loads(path.read_text())
    if any(
        report.get(k) != v or type(report.get(k)) is not type(v)
        for k, v in FUTURE_DEFINITION.items()
    ):
        raise ValueError(
            "First-dose population, window or endpoint differs from the frozen forecast"
        )
    n, counts = report.get("exposed"), report.get("counts")
    if (
        type(n) is not int
        or n < 1
        or not isinstance(counts, list)
        or len(counts) != 3
        or any(type(i) is not int or i < 0 for i in counts)
        or sum(counts) != n
        or not report.get("source")
    ):
        raise ValueError(
            "Provide a source and three nonoverlapping counts covering every exposed participant"
        )
    frozen = read("results")["preferred_first_dose"]
    return {
        k: float(np.dot(counts, loss_by_state(np.array([p]), False)[0]) / n)
        for k, p in frozen.items()
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--future", type=Path)
    args = cli.parse_args()
    if args.future:
        print(json.dumps(score_future(args.future), indent=2))
    else:
        output = json.dumps(evaluate(), indent=2, allow_nan=False) + "\n"
        target = ROOT / "results.json"
        if args.write:
            target.write_text(output)
        elif target.read_text() != output:
            raise ValueError("Scores differ from the archive")
        print("Verified draws and scores for both external comparisons")
