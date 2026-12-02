"""Verify native EMPF branches, checkpoint replay, support, readouts and donor pairing."""
import argparse
import json

import numpy as np
import pandas as pd
import torch
from scipy.spatial.distance import pdist

from generator import energy
from long_generators import GROUPS, INPUT, OUT as BASE, Run, SEEDS, load_run, prepare
from particlegan_host import ARMS, OUT, RankHead, make, restore
from particlegan_readout import MODELS, READOUTS, RANK_TOL, ranks
from score_long import profiles


def initializations(cfg, data):
    head = RankHead(cfg)
    raw = torch.zeros(32, requires_grad=True)
    torch.testing.assert_close(head(raw), torch.zeros(32), atol=2e-6, rtol=0.)
    torch.testing.assert_close(torch.autograd.grad(head(raw).sum(), raw)[0], torch.ones(32))
    for seed in SEEDS:
        legacy = Run("particlegan", seed)
        bound = make("split_bounded", "high", seed).net
        a, b = (make(model, "low", seed) for model in ("shared_linear", "shared_bounded"))
        for left, right in ((legacy.net.G, bound.G), (legacy.net.D, bound.D),
                            (legacy.net.prior, bound.prior), (a.G, b.G), (a.D, b.D), (a.P, b.P)):
            for x, y in zip(left.parameters(), right.parameters(), strict=True):
                assert torch.equal(x, y)
    def domain_replay(domain):
        fit = Run("particlegan", 11)
        fit.net.penalty.regularizer.input_domain = domain
        for _ in range(16):
            fit.update(data[0])
        return fit.sample(128, 900)
    np.testing.assert_array_equal(domain_replay("continuous"), domain_replay("auto"))


def legacy_audit(cfg, arrays):
    old = []
    for group in GROUPS:
        for seed in SEEDS:
            net = load_run("particlegan", group, seed, 40000).net
            rec = net.opt_d.record
            assert rec is net.prior_regularizer.empf_record is net.penalty.regularizer.record
            assert rec.calls == rec.observed_steps == net.completed_steps == 40000
            assert rec.proto_initialized and net.penalty.regularizer.lazy_k == 1
            assert net.penalty.regularizer.input_domain == "auto" and net.prior.code_law == "table"
            exact = net.sample(32, fixed_first_n=True).numpy()
            pred = net.sample(512, generator=torch.Generator().manual_seed(3000)).numpy()
            assert len(np.unique(pred, axis=0)) == len(np.unique(exact, axis=0)) == 32
            np.testing.assert_allclose(np.unique(pred, axis=0), np.unique(exact, axis=0), atol=1e-6)
            physical = ranks(exact, cfg)
            clip = (np.clip(physical, 0, 1) - np.array(cfg["center"])) / np.array(cfg["sd"])
            for cohort in ("dev", "external"):
                y = arrays[cohort, group].to_numpy()
                old.append(dict(group=group, seed=seed, cohort=cohort, donors=len(y),
                                calls=rec.calls, unique_in_512=32,
                                invalid_rank_fraction=np.mean((physical < -RANK_TOL) | (physical > 1+RANK_TOL)),
                                sampled_energy=energy(y, pred).mean(), exact_energy=energy(y, exact).mean(),
                                projected_exact_energy=energy(y, clip).mean()))
    return pd.DataFrame(old)


def check_fit(arm, group, seed, data):
    replay = restore(arm, group, seed, 300)
    for _ in range(700):
        replay.update(data)
    reference = restore(arm, group, seed, 1000)
    replay.verify(1000)
    for condition in (GROUPS if arm.startswith("shared") else [group]):
        np.testing.assert_array_equal(replay.sample(condition, 64, 73), reference.sample(condition, 64, 73))
    final = restore(arm, group, seed, 40000)
    initial = make(arm, group, seed)
    if arm == "split_bounded":
        modules = [(initial.net.G, final.net.G), (initial.net.D, final.net.D),
                   (initial.net.prior, final.net.prior)]
    else:
        modules = [(initial.G, final.G), (initial.D, final.D), (initial.P, final.P)]
    for start, end in modules:
        assert any(not torch.equal(a,b) for a,b in zip(start.parameters(),end.parameters(),strict=True))
    if arm == "split_bounded":
        assert final.net.opt_d.record.proto_initialized and final.net.penalty.regularizer.lazy_k == 1
    else:
        assert final.P.z.shape == (512, 8) and final.P.code_law == "table"
        assert final.P._empf_record is final.od.record and final.recipe.loss == "non_saturating"
        assert final.od.record.state_dict()["empf"]["ema_cond_energy"] is not None
        assert np.max(np.abs(final.sample("high", 128, 73)-final.sample("low", 128, 73))) > 1e-6
    rows = []
    with torch.no_grad():
        if arm == "split_bounded":
            n = len(final.net.prior.z)
            outputs = [(group, final.net.sample(n, fixed_first_n=True))]
        else:
            n = len(final.P.z)
            z, _ = final.P.sample(n, fixed_first_n=True)
            outputs = [(g, final.G(z, torch.eye(2)[i].expand(n, -1))) for i, g in enumerate(GROUPS)]
        for g, x in outputs:
            values = x.numpy()
            eig = np.linalg.eigvalsh(np.cov(values.T))
            rows.append(dict(model=arm, group=g, seed=seed, particles=n,
                             distinct_profiles=len(np.unique(values, axis=0)),
                             mean_particle_pair_distance=pdist(values).mean(),
                             covariance_effective_dimension=eig.sum()**2 / (eig @ eig)))
    return rows


def verify_scores():
    summary = pd.read_csv(OUT / "summary.csv").set_index(["cohort","model","readout"])
    legacy = pd.read_csv(BASE / "learning_curves.csv").query("step == 40000 and cohort != 'train'")
    for row in legacy.itertuples():
        model = "split_linear" if row.family == "particlegan" else row.family
        np.testing.assert_allclose(row.energy, summary.loc[(row.cohort,model,"final"),"energy"], rtol=1e-12)
    frame = pd.read_csv(OUT / "energy_by_person.csv")
    assert np.isfinite(frame.energy).all()
    assert not frame.duplicated(["sample","cohort","predicted_group","group","model","seed","readout"]).any()
    assert len(frame) == 42 * 2 * len(MODELS) * len(SEEDS) * len(READOUTS)
    assert len(summary) == 2 * len(MODELS) * len(READOUTS)
    tested = summary.reset_index()
    bounded = tested.model.str.endswith("_bounded") | tested.readout.eq("late_calibrated")
    assert tested[bounded].invalid_rank_fraction.eq(0).all()
    assert set(frame.query("cohort == 'dev'")['sample']).isdisjoint(frame.query("cohort == 'external'")['sample'])
    print("Archived final scores reproduce. All expected donor comparisons and rank bounds verified.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--legacy-only", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    cfg = json.loads((BASE / "transform.json").read_text())
    arrays = profiles(cfg)
    train_ids = {i for g in GROUPS for i in arrays["train",g].index}
    hold_ids = {i for g in GROUPS for split in ("dev","external") for i in arrays[split,g].index}
    assert len(train_ids) == 64 and len(hold_ids) == 42 and train_ids.isdisjoint(hold_ids)
    if not INPUT.exists():
        prepare()
    with np.load(INPUT) as raw:
        data = [torch.from_numpy(raw[f"train_{g}"]) for g in GROUPS]
    for group, x in zip(GROUPS, data):
        np.testing.assert_array_equal(x.numpy(), arrays["train",group].to_numpy(dtype=np.float32))
    initializations(cfg, data)
    audit = legacy_audit(cfg, arrays)
    audit.to_csv(OUT / "legacy_audit.csv", index=False)
    print(audit.to_string(index=False))
    if not a.legacy_only:
        support = []
        for arm in ARMS:
            for group in (GROUPS if arm == "split_bounded" else GROUPS[:1]):
                for seed in SEEDS:
                    support.extend(check_fit(arm, group, seed, data))
        pd.DataFrame(support).to_csv(OUT / "particle_support.csv", index=False)
        verify_scores()
        print("Verified 8 native 40,000-step fits and 700-step continuations from saved checkpoints.")


if __name__ == "__main__":
    main()
