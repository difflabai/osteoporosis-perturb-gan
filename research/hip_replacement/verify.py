"""Check archived forecasts against individual draws, outcomes, and feasible assignments."""

import json
from itertools import product

import numpy as np
from source import ROOT


def load(name):
    return json.loads((ROOT / name).read_text())


def verify():
    f = load("forecasts.json")
    r = load("results.json")
    t = load("trial_counts.json")
    for path in (ROOT / "fits").glob("*.json"):
        run = json.loads(path.read_text())
        with np.load(ROOT / "weights" / (path.stem + ".npz"), allow_pickle=False) as z:
            raw = z["draws"][:, :, 0]
            assert raw.shape == (6, 4096)
            assert np.array_equal(np.sum(raw > 0, axis=1), run["hard_positive_draws"])
            assert all(np.any(np.ptp(raw[i : i + 2], axis=0) > 0) for i in (0, 2, 4))
            assert all(np.array_equal(raw[i] > 0, raw[0] > 0) for i in range(6))
            assert all(
                any(key.startswith(part + ".") for key in z.files)
                for part in ("generator", "critic", "prior")
            )
    assert len(list((ROOT / "fits").glob("*.json"))) == 8

    calibrated = r["exploratory_source_thresholds"]["forecasts"]
    for trial, forecasts, output in [
        ("health", f, r["health"]),
        (
            "health",
            {"calibrated": calibrated},
            {"calibrated": r["exploratory_source_thresholds"]["scores"]},
        ),
        ("hope", {**f, "calibrated": calibrated}, r["exploratory_hope_transfer"]),
    ]:
        n = t[trial]["n"]
        for method, endpoints in forecasts.items():
            losses, errors = [], []
            for e, p in endpoints.items():
                y = t[trial]["events"][e]
                squared = []
                for arm in (0, 1):
                    observations = np.arange(n[arm]) < y[arm]
                    squared.extend((observations - p[arm]) ** 2)
                losses.append(np.mean(squared))
                errors.append(abs((p[1] - p[0]) - (y[1] / n[1] - y[0] / n[0])))
            assert np.isclose(np.mean(losses), output[method]["mean_brier"])
            assert np.isclose(
                np.mean(errors), output[method]["mean_absolute_difference_error"]
            )

    s = t["hope"]
    for year, ((ha, mh), (tha, mt)) in s["independent_over_assessed"].items():
        dh, dt = s["deaths"][year]
        nh, nt = s["n"]
        diffs = [
            (tha + new_t) / nt - (ha + new_h) / nh
            for new_t, new_h in product(
                range(nt - mt - dt + 1), range(nh - mh - dh + 1)
            )
        ]
        assert np.allclose(
            [min(diffs), max(diffs)],
            r["hope_alive_and_independent"][year]["total_minus_hemi_bounds"],
        )

    h = t["health"]
    trade = r["clinical_procedure_tradeoff"]
    instability, other = (
        trade[k]
        for k in (
            "operative_instability",
            "other_procedure_without_operative_instability",
        )
    )
    assert np.array_equal(np.add(instability, other), h["events"]["procedure"])
    for key, values in trade["weights"].items():
        burden = [
            np.repeat([float(key), 1.0, 0.0], [i, j, n - i - j])
            for i, j, n in zip(instability, other, h["n"], strict=True)
        ]
        delta = burden[1].mean() - burden[0].mean()
        se = sum(z.var(ddof=1) / len(z) for z in burden) ** 0.5
        assert np.allclose(
            [delta - 1.95996398454 * se, delta + 1.95996398454 * se],
            values["approx_95"],
        )
    assert not r["advance"]
    print(
        "Verified individual draw classifications, trial scores, outcome bounds and procedure weights"
    )


if __name__ == "__main__":
    verify()
