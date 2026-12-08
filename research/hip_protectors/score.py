"""Compare coverage forecasts and quantify fracture-risk targeting assumptions."""

import argparse
import numpy as np
import pandas as pd
from source import HERE, csv_file


def audit_hits(predicted, low, k):
    predicted = np.asarray(predicted)
    edge = np.partition(predicted, k - 1)[k - 1]
    tied = np.isclose(predicted, edge, rtol=0, atol=1e-10)
    selected = (predicted < edge) & ~tied
    chance = selected + (k - selected.sum()) * tied / tied.sum()
    return chance @ np.asarray(low)


def score():
    pred = pd.read_csv(HERE / "forecasts.csv", keep_default_na=False)
    h = pd.read_csv(HERE / "homes.csv")
    obs = dict(zip(h.home.astype(str), h.fall_coverage))
    arms = pd.read_csv(HERE / "randomized_arms.csv")
    external = dict(zip(arms.target, arms.worn_falls / arms.all_falls))
    external.update(hamburg_offer_cluster_mean=0.54, hamburg_control_cluster_mean=0.08)
    out = []
    validation = []
    cols = ["method", "variant", "seed", "step", "mass"]
    for key, group in pred.groupby(cols):
        de = group[group.fold != "all"].copy()
        assert de.target.is_unique and set(de.target) == set(obs)
        y = de.target.map(obs)
        mu = de.estimate
        for cut in (0.4, 0.5, 0.6):
            low = y < cut
            per_fold = sum(
                audit_hits(part.estimate, low.loc[part.index], 1)
                for _, part in de.groupby("fold")
            )
            out.append(
                dict(
                    zip(cols, key),
                    threshold=cut,
                    low_count=low.sum(),
                    n=len(de),
                    mae_pp=100 * abs(mu - y).mean(),
                    bias_pp=100 * (mu - y).mean(),
                    mean_coverage=mu.mean(),
                    observed_coverage=y.mean(),
                    reached_four=audit_hits(mu, low, 4),
                    reached_seven=audit_hits(mu, low, 7),
                    reached_one_per_fold=per_fold,
                    brier=np.nan
                    if key[0] == "proxy"
                    else np.mean(
                        (pd.to_numeric(de[f"p_below_{int(100 * cut)}"]) - low) ** 2
                    ),
                )
            )
        for row in group[group.fold == "all"].itertuples():
            actual = external[row.target]
            validation.append(
                dict(
                    zip(cols, key),
                    target=row.target,
                    estimate=row.estimate,
                    actual=actual,
                    error_pp=100 * (row.estimate - actual),
                )
            )
    return pd.DataFrame(out), pd.DataFrame(validation)


def offers():
    frame = pd.read_csv(HERE.parent / "care_home_review" / "queues.csv")
    quarter = frame.query(
        "fraction==.25 and endpoint=='hip' and missing_policy=='scored first' and province in ['BC', 'MB']"
    )
    q = quarter[
        (quarter.method == "FRS")
        | (
            (quarter.method == "conditional")
            & (quarter.setting == "primary")
            & (quarter.seed == "ensemble")
            & (quarter.step == 3000)
        )
    ]
    assert len(q) == 4
    result = []
    for row in q.itertuples():
        for target in (0.50, 0.80):
            lo, hi = row.captured_low / row.events, row.captured_high / row.events

            # q*r/(q*r + 1-q) = target, where r is the ratio of preventable fractions.
            def needed(share):
                return target * (1 - share) / ((1 - target) * share)

            result.append(
                dict(
                    province=row.province,
                    method=row.method,
                    reviewed=row.reviewed,
                    events=row.events,
                    captured_low=row.captured_low,
                    captured_high=row.captured_high,
                    equal_effect_share_low=lo,
                    equal_effect_share_high=hi,
                    target=target,
                    required_ratio_low=needed(hi),
                    required_ratio_high=needed(lo),
                )
            )
    return pd.DataFrame(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    models, external = score()
    for frame, name in [
        (models, "scores.csv"),
        (external, "external_coverage.csv"),
        (offers(), "offers.csv"),
    ]:
        csv_file(frame, name, a.write)
