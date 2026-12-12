"""Independent extraction of vertebral outcomes against unchanged Table 3 predictions."""

import argparse
import hashlib

import numpy as np
import pandas as pd

from trials import HERE, save

HASHES = {
    "clinical": "34743183c4c4749b16c02e330fa507b5659b5add41cddae63aceb0a1c3306eb6",
    "model": "8b5c8c4fee13c96872d3d67625d251a35212c33e57c42620f247f3e1ecd5be13",
    "chemistry": "b8a9e2408d9073dc0ee13fac1efd3169bb0b6c9273b6395060132eafb3ce0ee0",
}
BASIC = ["no_effect", "training_mean", "class", "hip_change", "hip_class"]
MORE = [
    "chemistry",
    "hip_chemistry",
    "v17",
    "hip_v17",
    "separate",
    "hip_separate",
    "direct",
    "hip_direct",
    "empirical",
    "hip_empirical",
]


def odds(p, q):
    if not (0 < p < 1 and 0 < q < 1):
        raise ValueError("Need two interior probabilities")
    return (p / (1 - p)) / (q / (1 - q))


def counts(a, b, c, d):
    t = np.array([a, b - a, c, d - c], float)
    if (
        min(b, d) <= 0
        or (t < 0).any()
        or not np.isfinite(t).all()
        or not np.equal(t, t.round()).all()
    ):
        raise ValueError("Expected participants, including people without an event")
    if not t.all():
        t += 0.5
    return t[0] * t[3] / (t[1] * t[2])


def ratio(r):
    if r.measure == "reported":
        assert r.reported_or > 0
        return r.reported_or
    if r.measure == "by_dose":
        return np.nan
    if r.measure == "rounded":
        return odds(r.active_proportion, r.control_proportion)
    if r.measure == "counts":
        return counts(r.active_events, r.active_n, r.control_events, r.control_n)
    raise ValueError(r.measure)


def load():
    v = {}
    for key, sig in HASHES.items():
        filename = HERE / (key + "_forecast.csv")
        if hashlib.sha256(filename.read_bytes()).hexdigest() != sig:
            raise ValueError("Forecast changed " + key)
        t = pd.read_csv(filename)
        x = t.query(
            "endpoint=='vertebral' and layer=='full' and comparison=='PBO' and sample=='other'"
        )
        assert x.trial.is_unique and x.drug.is_unique
        v[key] = x.reset_index(drop=True)
    pd.testing.assert_frame_equal(v["chemistry"], v["model"][v["chemistry"].columns])
    assert [len(v[a]) for a in ("clinical", "model")] == [8, 4]
    return {k: v[k] for k in ("clinical", "model")}


def observations():
    obs = pd.read_csv(HERE / "original.csv")
    arms = pd.read_csv(HERE / "regimens.csv")
    assert obs.trial.is_unique and len(obs) == 8
    t = arms[arms.trial.eq("Chesnut-2000")]
    a = obs[obs.trial.eq("Chesnut-2000")].iloc[0]
    assert t.n.sum() == a.active_n and t.events.sum() == a.active_events
    assert (
        t.control_events.eq(a.control_events).all()
        and t.control_n.eq(a.control_n).all()
    )
    assert not arms.duplicated(["trial", "level"]).any()
    obs["odds_ratio"] = [ratio(r) for r in obs.itertuples()]
    arms["odds_ratio"] = [
        odds(r.incidence, r.control_incidence)
        if pd.isna(r.events)
        else counts(r.events, r.n, r.control_events, r.control_n)
        for r in arms.itertuples()
    ]
    return obs, arms


def score(frame, cols, truth):
    t = frame[frame[truth].notna()].copy()
    assert t.trial.is_unique and (t[cols + [truth]] > 0).all().all()
    log_errors = np.log(t[cols].div(t[truth], axis=0))
    detail = pd.concat(
        [
            t[["trial", "drug", "bmd", "extrapolated", "measure", truth]].rename(
                columns={truth: "recorded"}
            ),
            log_errors.add_prefix("err_"),
        ],
        axis=1,
    )
    mae = log_errors.abs().mean()
    m = pd.DataFrame(
        {
            "model": cols,
            "eligible": len(frame),
            "measured": len(t),
            "mae": mae.values,
            "mean_signed": log_errors.mean().values,
            "worst": t.trial.loc[log_errors.abs().idxmax()].values,
        }
    )
    return detail, m


def sensitivity(values, obs):
    """Compare dosage and denominator alternatives without adding extra trials."""
    table = values["model"].merge(obs, on="trial", validate="1:1").set_index("trial")
    raw = table.odds_ratio.copy()
    tests = [
        ("reported_proportions", raw),
        ("drop_rounded", raw.drop("McCloskey-2004")),
    ]

    # Infer no unique denominator. Include all denominators consistent with displayed rates.
    def compatible(events, percent, limit):
        return [
            n
            for n in range(events, limit + 1)
            if percent - 0.05 <= events * 100 / n < percent + 0.05
        ]

    def combined(left, right):
        return sorted({x + y for x in left for y in right})

    acts = combined(compatible(5, 5.1, 105), compatible(3, 3.1, 107))
    ctrls = combined(compatible(10, 11.0, 104), compatible(7, 7.6, 107))
    assert acts and ctrls
    for a in acts:
        for b in ctrls:
            row = raw.copy()
            row["Watts-1990"] = counts(8, a, 17, b)
            tests.append((f"etidronate_{a}_{b}", row))
    # An alternative use of randomized n as denominator assumes no unrecorded cases.
    c = raw.copy()
    c["McCloskey-2004"] = counts(33, 292, 63, 301)
    tests.append(("clodronate_randomized_no_extra_cases", c))
    result = []
    for label, y in tests:
        t = y.dropna()
        x = table.loc[
            t.index,
            ["hip_change", "hip_v17", "hip_separate", "direct", "hip_chemistry"],
        ]
        m = np.log(x.div(t, axis=0)).abs().mean()
        result.append(
            {
                "source": label,
                "drugs": len(x),
                **m.to_dict(),
                "difference": m["hip_v17"] - m["hip_change"],
            }
        )
    return pd.DataFrame(result)


def run(write):
    obs, arms = observations()
    save("denominators", sensitivity(load(), obs), write)
    pieces = []
    results = []
    subsets = []
    for analysis, f in load().items():
        cols = BASIC + (MORE if analysis == "model" else [])
        y = f.merge(obs, on="trial", validate="1:1")
        assert len(y) == len(f)
        u = f.merge(arms, on="trial", validate="1:m")
        assert len(u) == (5 if analysis == "clinical" else 2)
        pieces.append(
            u[["trial", "level", "odds_ratio", "reported_rr", *cols]].assign(
                analysis=analysis
            )
        )
        for scope, rows in [
            ("all", y),
            ("without_fluoride", y[y.trial.ne("Riggs-1990")]),
            ("without_rounded", y[y.measure.ne("rounded")]),
            ("new_molecules", y[y.trial.ne("Reid-2018")]),
        ]:
            if analysis == "model" and scope == "without_fluoride":
                continue
            for outcome in ["odds_ratio", "reported_rr"]:
                if outcome == "reported_rr" and scope != "all":
                    continue
                detail, summary = score(rows, cols, outcome)
                if scope == "all":
                    results.append(
                        detail.assign(analysis=analysis, measure_of_effect=outcome)
                    )
                subsets.append(
                    summary.assign(
                        analysis=analysis, scope=scope, measure_of_effect=outcome
                    )
                )
    for name, blocks in [
        ("dose_comparisons", pieces),
        ("original_errors", results),
        ("original_summary", subsets),
    ]:
        save(name, pd.concat(blocks, ignore_index=True), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)
