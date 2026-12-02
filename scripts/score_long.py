"""Replay saved generator checkpoints on development and external monocyte profiles."""
import json

import numpy as np
import pandas as pd
import torch

from cohorts import bmd_cohort
from generator import energy
from long_generators import FAMILIES, GROUPS, OUT, SEEDS, STEPS, load_run


def profiles(manifest):
    raw, discovery = bmd_cohort("GSE56815")
    universe = raw.index[~raw.index.str.startswith("AFFX-")]
    external, labels = bmd_cohort("GSE7158")
    if not universe.isin(external.index).all() or not discovery.index.intersection(labels.index).empty:
        raise ValueError("Incompatible cohort IDs or probe platforms")
    panel = manifest["panel"]
    sd = np.array(manifest["sd"])
    center = np.array(manifest["center"])
    def transform(table):
        rank = table.loc[universe].rank(pct=True).T.loc[:, panel]
        if rank.isna().any().any():
            raise ValueError("Incomplete evaluation data")
        return (rank-center)/sd
    discovery_z, external_z = transform(raw), transform(external)
    arrays = {}
    for label, group in enumerate(GROUPS):
        ids = manifest["groups"][group]
        for split in ["train", "dev"]:
            arrays[split, group] = discovery_z.loc[ids[split]]
        arrays["external", group] = external_z.loc[labels.low.eq(label)]
    return arrays


def bootstrap_difference(frame, a, b, rng):
    """Contribution from a person is the average over both fit seeds."""
    pivot = frame.pivot_table(index=["group", "sample"], columns="arm", values="energy")
    diff = pivot[a] - pivot[b]
    draws = np.zeros(5000)
    for group in GROUPS:
        part = diff.loc[group].to_numpy()
        draws += rng.choice(part, size=(len(draws), len(part)), replace=True).sum(axis=1) / len(diff)
    lo, hi = np.quantile(draws, [.025, .975])
    return dict(a=a, b=b, people=len(diff), mean_difference=diff.mean(), lower=lo, upper=hi)


def score():
    torch.set_num_threads(1)
    cfg = json.loads((OUT / "transform.json").read_text())
    arrays = profiles(cfg)
    person_rows, diagnostics, wrong_group = [], [], []
    for group in GROUPS:
        other = next(g for g in GROUPS if g != group)
        for family in FAMILIES:
            for seed in SEEDS:
                for step in STEPS:
                    run = load_run(family, group, seed, step)
                    if family == "particlegan":
                        assert run.net.completed_steps == step
                    else:
                        assert {int(v["step"].item()) for v in run.opt.state.values()} == {step}
                    pred = run.sample(512, 3000)
                    ranks = pred*np.array(cfg["sd"]) + np.array(cfg["center"])
                    splits = ("train", "dev", "external") if step == STEPS[-1] else ("train", "dev")
                    for split in splits:
                        obs = arrays[split, group]
                        values = obs.to_numpy()
                        scores = energy(values, pred)
                        key = dict(cohort=split, group=group, family=family, seed=seed, step=step)
                        for sample, value in zip(obs.index, scores):
                            person_rows.append(dict(**key, sample=sample, energy=value))
                        diagnostics.append(dict(**key, energy=scores.mean(),
                            mean_rmse=np.mean((values.mean(axis=0)-pred.mean(axis=0))**2)**.5,
                            variance_mae=np.abs(values.var(axis=0, ddof=1)-pred.var(axis=0, ddof=1)).mean(),
                            outside_range=np.mean((ranks < 0) | (ranks > 1))))
                        if split in ("dev", "external") and step == STEPS[-1]:
                            other_obs = arrays[split, other]
                            for sample, value in zip(other_obs.index, energy(other_obs.to_numpy(), pred)):
                                wrong_group.append(dict(cohort=split, family=family, seed=seed,
                                                        sample=sample, mismatched_energy=value))
    rows = pd.DataFrame(person_rows)
    rows.to_csv(OUT / "energy_by_person.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(OUT / "diagnostics.csv", index=False)
    means = rows.groupby(["cohort", "family", "step"]).energy.mean().reset_index()
    means.to_csv(OUT / "learning_curves.csv", index=False)
    final = rows.query("step == 40000 and cohort != 'train'").copy()
    matched = final.merge(pd.DataFrame(wrong_group), on=["cohort", "family", "seed", "sample"],
                          validate="one_to_one")
    matched["matching_advantage"] = matched.mismatched_energy - matched.energy
    matched.groupby(["cohort","family"]).matching_advantage.mean().to_csv(OUT / "group_specificity.csv")
    comparisons = []
    rng = np.random.default_rng(419)
    for split, block in final.groupby("cohort"):
        families = block.assign(arm=block.family)
        for a, b in (("particlegan", "vae"), ("particlegan", "energy_mlp"), ("energy_mlp", "vae")):
            comparisons.append(dict(cohort=split, comparison="final_models",
                                    **bootstrap_difference(families, a, b, rng)))
    for family in FAMILIES:
        block = rows.query("cohort == 'dev' and family == @family")
        block = block.assign(arm=block.step.astype(str))
        for earlier in (300, 20000, 30000):
            comparisons.append(dict(cohort="dev", comparison=family,
                                    **bootstrap_difference(block, "40000", str(earlier), rng)))
    pd.DataFrame(comparisons).to_csv(OUT / "paired_differences.csv", index=False)
    print(means[means.step.eq(STEPS[-1])].to_string(index=False))


if __name__ == "__main__":
    score()
