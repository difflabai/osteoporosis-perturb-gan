"""Validate the external scores, randomized margins and future-scoring entry point."""

import numpy as np
from prospective import ENDPOINTS, evaluate
from study import ARMS, counts, load

trials = load("trials")
f = trials["focus"]
table = counts(f["60"])
test = load("results")
np.testing.assert_array_equal(table, [[647, 275, 76], [654, 281, 66]])
assert np.array_equal(table.sum(axis=1), [998, 1001])
for name, pred in load("forecasts").items():
    expanded = []
    for n, p in zip(table, np.array(pred), strict=True):
        labels = np.repeat(np.identity(3), n, axis=0)
        expanded.extend(np.square(labels - p).sum(axis=1))
    np.testing.assert_allclose(
        np.mean(expanded), test["models"][name]["brier"], rtol=1e-12
    )
assert not any(test["primary_beats_all"].values())
for key, r in test["coronary"].items():
    obs = np.array(r["coronary"]) + np.array(r["other"])
    if key in ("units", "transfused"):
        np.testing.assert_array_equal(
            obs[:, 0], [1866, 652] if key == "units" else [970, 413]
        )
    elif key in f["safety"]:
        np.testing.assert_array_equal(obs, f["safety"][key])
    p = r["policy"]
    q = 805 / 2016
    cad_rates = [events / n for events, n in r["coronary"]]
    np.testing.assert_allclose(
        p["selective_minus_restrictive"], q * (cad_rates[0] - cad_rates[1]), atol=1e-12
    )
for k in ("n", "death_30", "death_90", "barthel_independent_or_moderately_dependent"):
    rows = trials["trife"]
    np.testing.assert_array_equal(
        np.add(rows["nursing"][k], rows["sheltered"][k]), rows["all"][k]
    )
np.testing.assert_allclose(
    test["trife"]["death_90"]["effects"]["interaction"],
    (18 / 90 - 32 / 89) - (12 / 50 - 8 / 55),
)
# Exercise the future scorer with source counts. These checks never enter the trial results.
source = load("focus_training")
frozen = load("result_hip_forecasts")
example = {
    "trial": "ISRCTN28818784",
    **{k: dict(zip(ARMS, source[k], strict=True)) for k in ENDPOINTS},
}
calc = evaluate(example, frozen)
for j, key in enumerate(ENDPOINTS):
    result = calc["endpoints"][key]
    assert result["methods"]["empirical"]["contrast_error"] == 0.0
    for m, p in frozen.items():
        errors = []
        for (k, n), prob in zip(source[key], p[j], strict=True):
            y = np.arange(n) < k
            errors.extend(np.square(y - prob))
        np.testing.assert_allclose(np.mean(errors), result["methods"][m]["brier"])
assert calc["advance"] is False
assert (
    evaluate({k: v for k, v in example.items() if k != "death30"}, frozen)["advance"]
    is None
)
print(
    "Verified individual-state and binary scores, randomized margins, subgroup weighting and partial follow-up."
)
