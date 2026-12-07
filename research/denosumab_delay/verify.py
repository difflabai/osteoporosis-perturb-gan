"""Check source counts, the missing-dose tipping point and independent uncertainty arithmetic."""

import itertools
import math

import numpy as np
from forecast import ROOT
from scipy.stats import binomtest
from score import read


def possible_long_counts(target):
    # Check whether an integer-valued dataset in each histogram bin also has the
    # reported min, max and rounded mean. The two doses in the 254–296 bin straddle
    # some possible six-calendar-month plus sixteen-week thresholds.
    counts = target["histogram_counts"]
    edges = target["histogram_axis_days"]
    lows = np.repeat([0] + [edge + 1 for edge in edges[:-1]], counts)
    highs = np.repeat(edges, counts)
    lows = np.maximum(lows, 211)
    highs = np.minimum(highs, 471)
    highs[0] = 211
    lows[-1] = 471
    n = len(lows)
    sum_low = math.ceil((282.7 - 0.05) * n)
    sum_high = math.floor((282.7 + 0.05) * n)
    answers = []
    for cutoff in range(293, 297):
        uncertain = np.where((lows <= cutoff) & (highs > cutoff))[0]
        for long in itertools.product((False, True), repeat=len(uncertain)):
            lo, hi = lows.copy(), highs.copy()
            for i, above in zip(uncertain, long, strict=True):
                if above:
                    lo[i] = cutoff + 1
                else:
                    hi[i] = cutoff
            if lo.sum() <= sum_high and hi.sum() >= sum_low:
                answers.append(int((lo > cutoff).sum()))
    return min(answers), max(answers)


def verify():
    s = read("results.json")
    target = read("clinic.json")
    c = read("clinical.json")
    assert possible_long_counts(target) == (9, 11)
    assert [
        sum(target["completed_runs"][:15]),
        sum(target["completed_runs"][15:]),
        target["open_tail"],
    ] == [72, 149, 78]
    assert c["uk"]["Vertebral fractures"]["risk"] == [
        [2.2, 1.1, 3.6],
        [3.6, 1.6, 5.4],
        [10.1, 3.5, 19.1],
    ]
    assert (
        sum(c["korea"]["all"]["fractures"]) == 2323
        and sum(c["korea"]["vertebral"]["fractures"]) == 1223
    )
    assert c["cessation"]["fractured_after_stopping"][
        "Multiple vertebral fracture"
    ] == [12, 34]
    assert c["colorado"]["after_late"] == [5, 2]
    assert [
        c["colorado"]["case_listing"][k]["flagged_delay"] for k in ("PRE", "POST")
    ] == [8, 4]
    result = s["reported"]["methods"]
    np.testing.assert_allclose(
        result["empirical_risk_ratio"]["predicted"], 0.208 * (60 / 475) / (227 / 944)
    )
    assert s["reported"]["advances"] is False and all(
        v["scores"]["advances"] is False for v in s["chart"].values()
    )
    assert (60 + 71) / (475 + 71) < 227 / 944 <= (60 + 72) / (475 + 72)
    ci = binomtest(5, 15).proportion_ci()
    np.testing.assert_allclose(
        [p / (1 - p) * 609 / 322 for p in ci],
        s["impact"]["approx_independent_poisson_interval"],
    )
    for name, frac in (("primary", 0.168212890625), ("challenger", 0.166748046875)):
        data = []
        for seed in (22, 251):
            with np.load(ROOT / "weights" / f"{name}-{seed}.npz") as z:
                assert z["draws"].shape == (2, 4096, 1)
                data.append((z["draws"] > 0).mean(axis=(1, 2)))
        np.testing.assert_allclose(np.mean(data, axis=0), [frac, frac])
    print(
        "Verified per-dose forecasts, fracture counts, exact rate interval and feasible duration mixture"
    )


if __name__ == "__main__":
    verify()
