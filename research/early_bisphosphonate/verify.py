"""Verify scores on individual binary records and waiting bounds algebraically."""

import numpy as np
from scipy.stats import ttest_ind_from_stats
from statsmodels.stats.proportion import confint_proportions_2indep
from study import load


def verify():
    outcome = load("outcomes.json")
    results = load("results.json")
    bets = load("forecasts.json")["by_week"]
    # Independent transcription of the three disjoint states in the held-out arm.
    for k, (negative, positive_without_union, union) in {
        "2": (166, 28, 8),
        "6": (64, 43, 86),
        "8": (42, 33, 121),
    }.items():
        x = np.repeat([0, 1, 1], [negative, positive_without_union, union])
        y = np.repeat([0, 0, 1], [negative, positive_without_union, union])
        for m, p in bets[k]["conditional_union"].items():
            probabilities = np.array([p["below_three"], p["three_or_more"]])[x]
            np.testing.assert_allclose(
                np.mean((probabilities - y) ** 2), results["brier"][k][0][m]
            )
    v = [outcome["visits"][str(t)]["placebo"] for t in (2, 4, 6)]
    w = load("waiting.json")["monotone_union"]
    n = outcome["randomized"]["placebo"]
    unconfirmed = sum(n - i["union"] for i in v)
    confirmed_negative = sum(i["assessed"] - i["union"] for i in v)
    np.testing.assert_equal(
        w["complete_ascertainment"]["total_extra_person_weeks"],
        [2 * confirmed_negative, 2 * unconfirmed],
    )
    # With monotone union the largest possible cumulative set ever recorded
    # positive is capped by current negatives and by new positive readings.
    max_recorded = 0
    low = 0
    for visit in v:
        max_recorded = min(
            max_recorded + visit["union"], n - (visit["assessed"] - visit["union"])
        )
        low += 2 * (n - max_recorded)
    assert w["recorded_positive_required"]["total_extra_person_weeks"] == [
        low,
        2 * unconfirmed,
    ]
    assert outcome["malunion"] == {"alendronate": [70, 197], "placebo": [60, 182]}
    stat = ttest_ind_from_stats(12.7, 14.7, 198, 13.3, 16.0, 182, equal_var=False)
    assert abs(stat.pvalue - 0.7046) < 0.01
    assert results["randomized_union"]["4"]["missingness_only_rd"] == [
        48 / 215 - 71 / 206,
        61 / 215 - 52 / 206,
    ]
    np.testing.assert_allclose(
        results["week26_dash_mean_difference_and_ci"], [-0.6, -3.708, 2.508], atol=0.001
    )
    for wk, arms in outcome["visits"].items():
        treated, placebo = arms["alendronate"], arms["placebo"]
        ci = confint_proportions_2indep(
            treated["union"],
            treated["assessed"],
            placebo["union"],
            placebo["assessed"],
            method="newcomb",
        )
        np.testing.assert_allclose(
            ci, results["randomized_union"][wk]["observed_rd_and_95ci"][1:]
        )
    print(
        "Verified held-arm scores, restricted waiting bounds, primary missingness and functional comparison."
    )


if __name__ == "__main__":
    verify()
