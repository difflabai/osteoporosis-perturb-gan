"""Score frozen rankings against five-year fracture outcomes and account for censoring."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, HORIZON, baseline, outcomes, table
from forecast import BASE, PRIMARY


def allocation(score, k, counts=None):
    """Return expected selected multiplicity at a fixed budget, splitting cutoff ties."""
    score = np.asarray(score)
    counts = np.ones(len(score), int) if counts is None else counts
    if k == counts.sum():
        return counts.astype(float)
    order = np.argsort(-score, kind="stable")
    cut = score[order[np.searchsorted(counts[order].cumsum(), k, side="left")]]
    above, tie = score > cut, score == cut
    return counts * (above + tie * ((k - counts[above].sum()) / counts[tie].sum()))


def coverage(selected, events, known):
    events = np.asarray(events, bool)
    unresolved = selected[~np.asarray(known, bool)]
    hits = selected[events].sum()
    den = events.sum()
    # For a given number of unresolved cases, the extreme yields come from
    # placing them in the lowest or highest inclusion-probability records.
    sorted_unknown = np.sort(unresolved)
    n = np.arange(len(unresolved) + 1)
    lower = (hits + np.r_[0.0, sorted_unknown.cumsum()]) / (den + n)
    upper = (hits + np.r_[0.0, sorted_unknown[::-1].cumsum()]) / (den + n)
    return {
        "selected_hits": hits,
        "total_hits": int(den),
        "coverage": hits / den,
        "unresolved_selected": unresolved.sum(),
        "unresolved_total": len(unresolved),
        "coverage_min": lower.min(),
        "coverage_max": upper.max(),
    }


def censor_weights(y):
    time = y.time.to_numpy()
    # Reverse Kaplan–Meier; use survival immediately before an event or the horizon.
    times, counts = np.unique(
        time[~y.fracture.astype(bool) & (time < HORIZON)], return_counts=True
    )
    g = np.r_[
        1.0, np.cumprod([1 - d / (time >= t).sum() for t, d in zip(times, counts)])
    ]
    survival = g[np.searchsorted(times, np.minimum(time, HORIZON), side="left")]
    assert np.all(survival > 0)
    return y.known.to_numpy() / survival


def score(cache, write):
    pred = pd.read_csv(HERE / "forecasts.csv").set_index("source_row")
    data = baseline(cache)
    assert pred.index.equals(data.index) and pred.group.eq(data.group).all()
    y = outcomes(cache, pred.index)
    methods = BASE + [c for c in pred if c.startswith(("primary_", "challenger_"))]
    scores = []
    calibration = []
    paired = []
    selections = []
    audit = []
    for group, frame in pred.groupby("group"):
        lab = y.loc[frame.index]
        known = lab.known.to_numpy()
        events = lab.event.to_numpy()
        weight = censor_weights(lab)
        n = len(frame)
        assert n == 604 and not np.any(events & ~known)
        audit.append(
            {
                "group": group,
                "n": n,
                "known": known.sum(),
                "early_censored": (~known).sum(),
                "recorded": events.sum(),
                "first_femur": lab.femur.sum(),
                "events_after_horizon": (
                    lab.fracture.eq(1) & lab.time.gt(HORIZON)
                ).sum(),
            }
        )
        for method in methods:
            rank = frame[method].to_numpy()
            for fraction in (0.1, 0.25, 0.5, 1.0):
                k = int(n * fraction)
                sel = allocation(rank, k)
                assert np.isclose(sel.sum(), k)
                result = coverage(sel, events, known)
                scores.append(
                    dict(
                        group=group,
                        method=method,
                        slots=k,
                        **result,
                        femur_selected=sel @ lab.femur.to_numpy(float),
                        femur_total=int(lab.femur.sum()),
                        ipcw_coverage=(sel * weight) @ events / (weight @ events),
                    )
                )
                if fraction == 0.25 and method in [*BASE, PRIMARY]:
                    selections.extend(
                        {"source_row": i, "group": group, "method": method, "prob": p}
                        for i, p in zip(frame.index, sel)
                    )
        for method in ["source_prevalence", "ridge", "cox", PRIMARY]:
            prob = frame[method].to_numpy()
            losses = (prob - events) ** 2
            for key, sel in [
                ("all", np.ones(n)),
                ("top_quarter", allocation(prob, n // 4)),
            ]:
                calibration.append(
                    {
                        "group": group,
                        "method": method,
                        "scope": key,
                        "predicted_all": np.average(prob, weights=sel),
                        "observed_known": np.average(events[known], weights=sel[known]),
                        "observed_ipcw": (sel * weight) @ events / sel.sum(),
                        "brier_known": np.average(losses[known], weights=sel[known]),
                        "brier_ipcw": (sel * weight) @ losses / sel.sum(),
                    }
                )
        # Resample women with predictions fixed, recomputing the quota in each draw.
        rng = np.random.default_rng(543 + int(group))
        reps = 2000
        k = n // 4
        baselines = BASE
        cols = [*baselines, PRIMARY]
        methods_array = [frame[c].to_numpy() for c in cols]
        point = [allocation(arr, k) @ events for arr in methods_array]
        differences = np.empty((reps, len(baselines)))
        for j in range(reps):
            counts = np.bincount(rng.integers(n, size=n), minlength=n)
            yields = [allocation(arr, k, counts) @ events for arr in methods_array]
            differences[j] = yields[-1] - np.array(yields[:-1])
        for j, b in enumerate(baselines):
            lo, hi = np.quantile(differences[:, j], [0.025, 0.975])
            paired.append(
                {
                    "group": group,
                    "comparator": b,
                    "extra_recorded": point[-1] - point[j],
                    "lo": lo,
                    "hi": hi,
                }
            )
    for rows, name in [
        (scores, "review_scores"),
        (calibration, "calibration"),
        (paired, "paired_differences"),
        (selections, "early_reviews"),
        (audit, "followup"),
    ]:
        table(pd.DataFrame(rows), name + ".csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)
