"""ParticleGAN ablation for a continuous, bounded BMD measurement."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import json

import numpy as np
import pandas as pd
import torch
from particlegan import UpdatePolicy, get_recipe, serial_autograd
from particlegan.empf import bind_empf_record
from particlegan.optim.constraint_geometry import constraint_geometry_backward
from particlegan.training import GANTrainer
from torch import nn

from cohorts import RESULTS, file_hash
from long_generators import GROUPS, INPUT, OUT as BASE, SEEDS, prepare

OUT = RESULTS / "particlegan_usage"
STATES = (20000, 30000, 40000)
SAVES = (300, 1000, 10000, *STATES)
ARMS = ("split_bounded", "shared_linear", "shared_bounded")


class RankHead(nn.Module):
    """Map a standardized real-valued output to valid standardized ranks."""
    def __init__(self, transform):
        super().__init__()
        m = torch.tensor(transform["center"], dtype=torch.float32)
        s = torch.tensor(transform["sd"], dtype=torch.float32)
        self.register_buffer("center", m)
        self.register_buffer("sd", s)
        self.register_buffer("offset", torch.logit(m))
        self.register_buffer("scale", s/(m*(1-m)))

    def forward(self, x):
        return (torch.sigmoid(self.offset + self.scale*x)-self.center)/self.sd


class ConditionalMLP(nn.Module):
    def __init__(self, n_inputs, n_outputs, head=None):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(n_inputs+2, 32), nn.Tanh(), nn.Linear(32, n_outputs))
        self.head = head if head is not None else nn.Identity()

    def forward(self, x, bmd):
        return self.head(self.net(torch.cat((x, bmd), dim=1)))


class SharedFit:
    """Conditional EMPF update adapted from the ALZ donor-bag training loop."""
    def __init__(self, arm, seed, transform):
        self.recipe = r = get_recipe("gan", trainer="empf", total_steps=40000, z_dim=8,
                                     num_particles=512, batch_size=32, reg_every=1)
        torch.manual_seed(seed)
        head = RankHead(transform) if arm == "shared_bounded" else nn.Identity()
        self.G = ConditionalMLP(8, 32, head)
        self.D = ConditionalMLP(32, 1)
        self.P = r.make_prior(generator=torch.Generator().manual_seed(seed+2))
        self.og, self.od = r.make_optimizers(self.G, self.D, self.P)
        self.penalty = r.make_critic_penalty(self.od, input_domain="continuous")
        self.loss = r.make_loss()
        self.reg = r.make_prior_regularizer(prior=self.P, reference=self.P, weight=1.)
        bind_empf_record(self.od.record, self.loss, self.reg)
        self.policy = UpdatePolicy(r, self.G, self.D, prior=self.P, generator_optimizer=self.og,
                                   critic_optimizer=self.od, penalty=self.penalty, seed=seed,
                                   row_semantics="conditional", streams={
                                       name: torch.Generator().manual_seed(seed+offset)
                                       for name, offset in [("latent_generator", 7), ("penalty_generator", 8),
                                                            ("eval_generator", 9), ("noise_generator", 10)]})
        self.rng = torch.Generator().manual_seed(seed+3)
        self.labels = torch.eye(2).repeat_interleave(16, dim=0)

    def update(self, data):
        p, pen, rec = self.policy, self.penalty, self.od.record
        with serial_autograd():
            # Keep real and fake condition rows aligned for the native penalty.
            real = torch.cat([group[torch.randint(len(group), (16,), generator=self.rng)] for group in data])
            c = self.labels
            p.begin_step(real, game_record=rec, execution_limit=40000)
            self.D.train()
            self.G.eval()
            with torch.no_grad():
                z, _ = self.P.sample(32, generator=p.latent_generator)
                p.observe_support(z)
                fake = self.G(z, c)
            p.observe_critic_pair(real, fake)
            adv = self.loss.d_loss(self.D(real, c), self.D(fake, c))
            d_loss = adv + pen(self.D, real, fake, c)
            self.od.zero_grad()
            d_loss.backward()
            self.od.step()
            p.after_critic_step()
            self.D.eval().requires_grad_(False)
            self.G.train()
            z, ids = self.P.sample(32, generator=p.latent_generator)
            g_loss = self.loss.g_loss(self.D(self.G(z, c), c))
            total = g_loss + self.recipe.prior_reg * self.reg(self.P.z)
            self.og.zero_grad()
            p.observe_sampled_rows(ids)
            constraint_geometry_backward(total, self.og, (g_loss,))
            p.after_generator_backward(loss_gan=g_loss.detach(), loss_critic=adv.detach())
            self.og.step()
            p.after_generator_step()
            self.D.requires_grad_(True)
            p.finish_step()

    @torch.no_grad()
    def sample(self, group, n, seed):
        z, _ = self.P.sample(n, generator=torch.Generator().manual_seed(seed))
        c = torch.eye(2)[GROUPS.index(group)].expand(n, -1)
        return self.G(z, c).numpy()

    def state(self):
        return dict(policy=self.policy.state_dict(), rng=self.rng.get_state(),
                    reg=self.recipe.prior_regularizer_checkpoint(self.reg))

    def restore(self, state):
        self.policy.load_state_dict(state["policy"])
        self.recipe.restore_prior_regularizer(self.reg, state["reg"].get("prior_regularizer"))
        self.rng.set_state(state["rng"])

    def verify(self, step):
        rec = self.od.record
        native = rec.state_dict()["empf"]
        assert rec.calls == rec.observed_steps == self.policy.completed_steps == step
        assert self.penalty.regularizer.lazy_k == 1 and self.penalty.regularizer.input_domain == "continuous"
        assert self.D._empf_record is self.reg.empf_record is self.og._empf_record is rec
        assert self.penalty.regularizer.record is rec and not native["proto_initialized"]
        assert self.D(torch.zeros(32, 32), self.labels)._empf_conditioned


class SplitFit:
    def __init__(self, group, seed, transform):
        self.index = GROUPS.index(group)
        torch.manual_seed(seed)
        recipe = get_recipe("gan", trainer="empf", total_steps=40000, z_dim=4,
                            num_particles=32, batch_size=16)
        generator = nn.Sequential(nn.Linear(4, 32), nn.Tanh(), nn.Linear(32, 32), RankHead(transform))
        critic = nn.Sequential(nn.Linear(32, 32), nn.Tanh(), nn.Linear(32, 1), nn.Flatten(0))
        self.net = GANTrainer(recipe, generator, critic, seed=seed, penalty_options={"input_domain":"continuous"})
        self.rng = torch.Generator().manual_seed(seed+3)

    def update(self, data):
        train = data[self.index]
        def batch():
            return train[torch.randint(len(train), (16,), generator=self.rng)]
        self.net.step(batch(), generator_real=batch)

    def sample(self, group, n, seed):
        if GROUPS.index(group) != self.index:
            raise ValueError("Incorrect BMD stratum for this generator")
        return self.net.sample(n, generator=torch.Generator().manual_seed(seed)).numpy()

    def state(self):
        return dict(trainer=self.net.state_dict(), rng=self.rng.get_state())

    def restore(self, state):
        self.net.load_state_dict(state["trainer"])
        self.rng.set_state(state["rng"])

    def verify(self, step):
        rec = self.net.opt_d.record
        assert rec.calls == rec.observed_steps == self.net.completed_steps == step


def make(arm, group, seed):
    transform = json.loads((BASE / "transform.json").read_text())
    if arm == "split_bounded":
        return SplitFit(group, seed, transform)
    if arm not in ARMS:
        raise ValueError(arm)
    return SharedFit(arm, seed, transform)


def fit_dir(arm, group, seed):
    label = group if arm == "split_bounded" else "both"
    return OUT / "fits" / f"{arm}_{label}_{seed}"


def restore(arm, group, seed, step):
    path = fit_dir(arm, group, seed) / f"{step}.pt"
    q = torch.load(path, map_location="cpu", weights_only=False)
    assert q["identity"] == [path.parent.name, step, file_hash(BASE / "transform.json")]
    fit = make(arm, group, seed)
    fit.restore(q["state"])
    fit.verify(step)
    return fit


def train(job):
    torch.set_num_threads(1)
    arm, group, seed = job
    folder = fit_dir(arm, group, seed)
    folder.mkdir(parents=True, exist_ok=True)
    with np.load(INPUT) as raw:
        data = [torch.from_numpy(raw[f"train_{g}"]) for g in GROUPS]
    fit = make(arm, group, seed)
    last = 0
    for step in SAVES:
        file = folder / f"{step}.pt"
        if file.exists():
            fit = restore(arm, group, seed, step)
        else:
            for _ in range(last, step):
                fit.update(data)
            fit.verify(step)
            if not np.isfinite(fit.sample(group, 64, 429)).all():
                raise FloatingPointError(file)
            q = dict(identity=[folder.name, step, file_hash(BASE / "transform.json")], state=fit.state())
            torch.save(q, file.with_suffix(".tmp"))
            file.with_suffix(".tmp").replace(file)
            print(folder.name, step, flush=True)
        last = step


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(dest="action", required=True)
    t = cmd.add_parser("train")
    t.add_argument("--workers", type=int, default=8)
    s = cmd.add_parser("sample")
    s.add_argument("--arm", choices=ARMS, default="shared_bounded", help="Default: shared bounded ParticleGAN")
    s.add_argument("--bmd", choices=GROUPS, required=True)
    s.add_argument("--seed", choices=SEEDS, type=int, default=11)
    s.add_argument("--readout", choices=("final", "late", "late_calibrated"), default="final")
    s.add_argument("--sample-seed", type=int, default=1981)
    s.add_argument("--n", type=int, default=4)
    a = p.parse_args()
    torch.set_num_threads(1)
    if a.action == "train":
        prepare()
        jobs = [(arm, group, seed) for arm in ARMS
                for group in (GROUPS if arm == "split_bounded" else GROUPS[:1]) for seed in SEEDS]
        with ProcessPoolExecutor(max_workers=a.workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            list(pool.map(train, jobs))
    else:
        if a.n < 1:
            p.error("--n must be positive")
        from particlegan_readout import calibrate, mixture, ranks, sampler
        cfg = json.loads((BASE / "transform.json").read_text())
        if a.readout == "final":
            z = sampler(a.arm, a.bmd, a.seed, 40000)(a.n, a.sample_seed)
        else:
            samplers = [sampler(a.arm, a.bmd, a.seed, step) for step in STATES]
            z = mixture(samplers, a.n, a.sample_seed)
            if a.readout == "late_calibrated":
                coefficients = json.loads((OUT / "calibration.json").read_text())
                z = calibrate(z, coefficients[f"{a.arm}/{a.bmd}/{a.seed}"], cfg)
        values = ranks(z, cfg, bounded=a.arm.endswith("_bounded") or a.readout == "late_calibrated")
        print(pd.DataFrame(values, columns=cfg["panel"]).to_csv(index=False), end="")


if __name__ == "__main__":
    main()
