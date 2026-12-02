"""Compare raw networks, three-state mixtures and training-only calibration on the same donors."""
import json

import numpy as np
import pandas as pd
import torch
from scipy.spatial.distance import cdist, pdist

from long_generators import GROUPS, OUT as BASE, SEEDS
from particlegan_host import OUT, STATES
from particlegan_readout import MODELS, READOUTS, RANK_TOL, calibrate, fit_calibration, mixture, ranks, sampler
from score_long import bootstrap_difference, profiles


def evaluate(cfg, arrays, model, group, seed):
    functions = [sampler(model, group, seed, step) for step in STATES]
    train = arrays["train", group].to_numpy()
    coefficients = fit_calibration(mixture(functions, 3072, 8000), train)
    final = functions[-1](512, 3000)
    late = mixture(functions, 512, 6000)
    samples = (final, late, calibrate(late, coefficients, cfg))
    people, diagnostics = [], []
    for readout, pred in zip(READOUTS, samples, strict=True):
        physical = ranks(pred, cfg)
        invalid = np.mean((physical < -RANK_TOL) | (physical > 1+RANK_TOL))
        at_endpoint = np.mean((np.abs(physical) < RANK_TOL) | (np.abs(physical-1) < RANK_TOL))
        nearest_training = cdist(pred, train).min(axis=1).mean()
        key = dict(model=model, readout=readout, seed=seed, predicted_group=group)
        # The self-distance term includes both triangles and the diagonal of zeros.
        half_self_distance = pdist(pred).sum() / len(pred)**2
        for cohort in ("dev", "external"):
            for target in GROUPS:
                obs = arrays[cohort, target]
                y = obs.to_numpy()
                scores = cdist(y, pred).mean(axis=1) - half_self_distance
                for sample, value in zip(obs.index, scores):
                    people.append(dict(**key, cohort=cohort, group=target, sample=sample, energy=value))
                if group == target:
                    cov = np.cov(y.T)
                    diagnostics.append(dict(**key, cohort=cohort, donors=len(y), invalid_rank_fraction=invalid,
                                            endpoint_fraction=at_endpoint, unique_rows=len(np.unique(pred, axis=0)),
                                            mean_nearest_training_distance=nearest_training,
                                            mean_pair_distance=2*half_self_distance*len(pred)/(len(pred)-1),
                                            covariance_relative_error=np.linalg.norm(np.cov(pred.T)-cov)/np.linalg.norm(cov)))
    return coefficients, people, diagnostics


def score():
    torch.set_num_threads(1)
    cfg = json.loads((BASE / "transform.json").read_text())
    arrays = profiles(cfg)
    people, diagnostic_rows, coefficients = [], [], {}
    for model in MODELS:
        for group in GROUPS:
            for seed in SEEDS:
                cal, by_person, stats = evaluate(cfg, arrays, model, group, seed)
                coefficients[f"{model}/{group}/{seed}"] = cal
                people.extend(by_person)
                diagnostic_rows.extend(stats)
    (OUT / "calibration.json").write_text(json.dumps(coefficients, indent=2)+"\n")
    frame = pd.DataFrame(people)
    frame.to_csv(OUT / "energy_by_person.csv", index=False)
    diagnostics = pd.DataFrame(diagnostic_rows)
    diagnostics.to_csv(OUT / "diagnostics.csv", index=False)
    right = frame[frame.predicted_group.eq(frame.group)].drop(columns="predicted_group")
    wrong = frame[frame.predicted_group.ne(frame.group)].drop(columns="predicted_group")
    keys = ["model", "readout", "seed", "cohort", "group", "sample"]
    paired = right.merge(wrong, on=keys, validate="one_to_one", suffixes=("", "_wrong"))
    paired["condition_advantage"] = paired.energy_wrong - paired.energy
    summary = paired.groupby(["cohort", "model", "readout"])[["energy", "condition_advantage"]].mean()
    # Each seed and predicted group contributes 512 draws to the rank diagnostics.
    diag = diagnostics.groupby(["cohort", "model", "readout"])[
        ["invalid_rank_fraction", "endpoint_fraction", "covariance_relative_error", "unique_rows", "mean_pair_distance"]].mean()
    summary = summary.join(diag)
    summary.to_csv(OUT / "summary.csv")
    score_contrasts(right)
    rng = np.random.default_rng(863)
    condition = []
    for (model, readout, cohort), block in frame.groupby(["model", "readout", "cohort"]):
        view = block.assign(arm=np.where(block.group.eq(block.predicted_group), "correct", "opposite"))
        condition.append(dict(model=model, readout=readout, cohort=cohort,
                              **bootstrap_difference(view, "opposite", "correct", rng)))
    pd.DataFrame(condition).to_csv(OUT / "condition_effect.csv", index=False)
    def energies(model, readout="final"):
        return summary.xs((model, readout), level=("model", "readout")).energy
    raw_shared = summary.xs(("shared_bounded", "final"), level=("model", "readout"))
    preferred = bool(raw_shared.invalid_rank_fraction.eq(0).all() and
                     (energies("shared_bounded") < energies("split_linear")).all())
    decision = dict(prefer_shared_bounded_to_original=preferred,
                    rank_roundoff_tolerance=RANK_TOL, reused_evaluation_cohorts=True,
                    raw_shared_beats_energy_mlp_on_both=bool((energies("shared_bounded") < energies("energy_mlp")).all()),
                    calibrated_shared_beats_energy_mlp_on_both=bool((energies("shared_bounded", "late_calibrated") <
                                                                      energies("energy_mlp", "late_calibrated")).all()),
                    fit_seeds=list(SEEDS), late_steps=list(STATES), final_sample_seed=3000,
                    late_sample_seed=6000, calibration_seed=8000, samples_per_evaluation=512,
                    calibration_draws_per_stratum_seed=3072)
    (OUT / "decision.json").write_text(json.dumps(decision, indent=2)+"\n")
    sample_sensitivity(cfg, arrays, coefficients)
    print(summary.energy.unstack("readout").round(4))
    print(decision)


def sample_sensitivity(cfg, arrays, coefficients):
    """Secondary check of Monte Carlo variation with donors, fits and calibration held fixed."""
    rows = []
    for model in ("shared_bounded", "energy_mlp", "vae"):
        for group in GROUPS:
            for seed in SEEDS:
                draws = [sampler(model, group, seed, step) for step in STATES]
                cal = coefficients[f"{model}/{group}/{seed}"]
                for replicate in range(8):
                    stream = 10000 + 17*replicate
                    final = draws[-1](512, stream)
                    adjusted = calibrate(mixture(draws, 512, stream), cal, cfg)
                    for readout, pred in (("final", final), ("late_calibrated", adjusted)):
                        half_self = pdist(pred).sum() / len(pred)**2
                        for cohort in ("dev", "external"):
                            y = arrays[cohort, group]
                            scores = cdist(y, pred).mean(axis=1) - half_self
                            rows.append(dict(model=model, group=group, seed=seed, replicate=replicate,
                                             readout=readout, cohort=cohort, people=len(y), total=scores.sum()))
    sums = pd.DataFrame(rows).groupby(["cohort", "model", "readout", "replicate"])[["total", "people"]].sum()
    (sums.total / sums.people).rename("energy").to_csv(OUT / "sample_sensitivity.csv")


def score_contrasts(right):
    raw = [(a+"/final", b+"/final") for a, b in [
        ("split_bounded", "split_linear"), ("shared_bounded", "shared_linear"),
        ("shared_bounded", "split_linear"), ("shared_bounded", "split_bounded"),
        ("shared_linear", "split_linear"), ("shared_bounded", "energy_mlp"),
        ("shared_bounded", "vae")]]
    adjusted = [(f"shared_bounded/{mode}", f"{b}/{mode}") for mode in ("late", "late_calibrated")
                for b in ("split_linear", "energy_mlp", "vae")]
    effects = [(f"{m}/{later}", f"{m}/{earlier}") for m in MODELS
               for later, earlier in (("late", "final"), ("late_calibrated", "late"))]
    rng = np.random.default_rng(419)
    results = []
    for cohort, data in right.groupby("cohort"):
        block = data.assign(arm=data.model + "/" + data.readout)
        for a, b in raw + adjusted + effects:
            results.append(dict(cohort=cohort, **bootstrap_difference(block, a, b, rng)))
    pd.DataFrame(results).to_csv(OUT / "paired_differences.csv", index=False)


if __name__ == "__main__":
    score()
