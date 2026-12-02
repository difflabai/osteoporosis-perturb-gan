"""Fit, resume and sample the long-duration BMD generators on identical donor splits."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json

import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from torch import nn

from cohorts import DATA, RESULTS, bmd_cohort, file_hash
from generator import build

OUT = RESULTS / "long_training"
INPUT = DATA / "long_training.npz"
STEPS = (300, 1000, 5000, 10000, 20000, 30000, 40000)
FAMILIES = ("particlegan", "vae", "energy_mlp")
GROUPS = ("high", "low")
SEEDS = (11, 29)
BATCH = 16
LATENT = 4
N_PROBES = 32


def prepare():
    """Build discovery transforms from training donors only."""
    OUT.mkdir(exist_ok=True, parents=True)
    p, meta = bmd_cohort("GSE56815")
    universe = p.index[~p.index.str.startswith("AFFX-")]
    ranks = p.loc[universe].rank(pct=True).T
    a, b = train_test_split(meta.index, test_size=16, random_state=419,
                            stratify=meta.low.astype(str) + meta.state)
    panel = ranks.loc[a].var().nlargest(N_PROBES).index
    center = ranks.loc[a, panel].mean()
    sd = ranks.loc[a, panel].std()
    z = (ranks[panel] - center) / sd
    manifest = dict(panel=panel.tolist(), center=center.tolist(), sd=sd.tolist(),
                    discovery_sha256=file_hash(DATA / "GSE56815_series_matrix.txt.gz"),
                    rank_universe_count=len(universe), groups={})
    arrays = {}
    for label, group in enumerate(GROUPS):
        subset = {}
        for name, ids in [("train", a), ("dev", b)]:
            ids = ids[meta.loc[ids, "low"] == label]
            arrays[f"{name}_{group}"] = z.loc[ids].to_numpy(np.float32)
            subset[name] = ids.tolist()
        manifest["groups"][group] = subset
    (OUT / "transform.json").write_text(json.dumps(manifest, indent=2)+"\n")
    np.savez_compressed(INPUT, **arrays)


def decoder():
    return nn.Sequential(nn.Linear(LATENT, 32), nn.Tanh(), nn.Linear(32, N_PROBES))


class VAE(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(N_PROBES, 32), nn.Tanh(), nn.Linear(32, 2 * LATENT))
        self.decoder = decoder()
        self.log_sd = nn.Parameter(torch.full((N_PROBES,), -0.5))

    def loss(self, real, rng):
        mu, logvar = self.encoder(real).chunk(2, dim=1)
        logvar = logvar.clamp(-12, 8)
        noise = torch.randn(mu.shape, generator=rng)
        predicted = self.decoder(mu + (0.5 * logvar).exp() * noise)
        log_sd = self.log_sd.clamp(-5, 3)
        nll = (0.5 * ((real-predicted) * (-log_sd).exp()).square() + log_sd).sum(dim=1)
        kl = 0.5 * (mu.square() + logvar.exp() - 1 - logvar).sum(dim=1)
        return (nll + kl).mean()


class Run:
    def __init__(self, family, seed):
        self.family = family
        self.rng = torch.Generator().manual_seed(seed + 3)
        self.noise = torch.Generator().manual_seed(seed + 5)
        torch.manual_seed(seed)
        if family == "particlegan":
            self.net = build(seed, steps=STEPS[-1])
        else:
            self.net = VAE() if family == "vae" else decoder()
            self.opt = torch.optim.Adam(self.net.parameters(), lr=.001)

    def update(self, data):
        def batch():
            return data[torch.randint(len(data), (BATCH,), generator=self.rng)]
        real = batch()
        if self.family == "particlegan":
            self.net.step(real, generator_real=batch)
            return
        if self.family == "vae":
            loss = self.net.loss(real, self.noise)
        else:
            x1, x2 = self.net(torch.randn(2*BATCH, LATENT, generator=self.noise)).chunk(2)
            loss = 0.5 * ((x1-real).norm(dim=1) + (x2-real).norm(dim=1) - (x1-x2).norm(dim=1)).mean()
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()

    @torch.no_grad()
    def sample(self, n=512, seed=3000):
        rng = torch.Generator().manual_seed(seed)
        if self.family == "particlegan":
            sample = self.net.sample(n, generator=rng)
        else:
            z = torch.randn(n, LATENT, generator=rng)
            if self.family == "vae":
                mu = self.net.decoder(z)
                sample = mu + self.net.log_sd.clamp(-5, 3).exp() * torch.randn(mu.shape, generator=rng)
            else:
                sample = self.net(z)
        if not torch.isfinite(sample).all():
            raise ValueError("Non-finite predictions")
        return sample.numpy()

    def pack(self):
        state = dict(net=self.net.state_dict(), rng=self.rng.get_state(), noise=self.noise.get_state())
        if self.family != "particlegan":
            state["optimizer"] = self.opt.state_dict()
        return state

    def restore(self, state):
        self.net.load_state_dict(state["net"])
        self.rng.set_state(state["rng"])
        self.noise.set_state(state["noise"])
        if self.family != "particlegan":
            self.opt.load_state_dict(state["optimizer"])


def checkpoint_dir(family, group, seed):
    return OUT / "fits" / f"{family}_{group}_{seed}"


def load_run(family, group, seed, step):
    path = checkpoint_dir(family, group, seed) / f"{step}.pt"
    record = torch.load(path, map_location="cpu", weights_only=False)
    expected = (family, group, seed, step, file_hash(OUT / "transform.json"))
    if tuple(record["configuration"]) != expected:
        raise ValueError(f"Checkpoint metadata mismatch at {path}")
    run = Run(family, seed)
    run.restore(record["state"])
    return run


def train_run(job):
    family, group, seed = job
    torch.set_num_threads(1)
    folder = checkpoint_dir(family, group, seed)
    folder.mkdir(exist_ok=True, parents=True)
    with np.load(INPUT) as arrays:
        data = torch.from_numpy(arrays[f"train_{group}"])
    done = 0
    run = Run(family, seed)
    for end in STEPS:
        path = folder / f"{end}.pt"
        if path.exists():
            run = load_run(family, group, seed, end)
        else:
            for _ in range(done, end):
                run.update(data)
            run.sample(8)
            record = dict(configuration=(family, group, seed, end, file_hash(OUT / "transform.json")),
                          state=run.pack())
            path_tmp = path.with_suffix(".tmp")
            torch.save(record, path_tmp)
            path_tmp.replace(path)
            print(f"{family} {group} seed {seed}: {end}", flush=True)
        done = end


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    fit = commands.add_parser("train")
    fit.add_argument("--workers", type=int, default=6)
    sample = commands.add_parser("sample")
    sample.add_argument("--family", required=True, choices=FAMILIES)
    sample.add_argument("--bmd", required=True, choices=GROUPS)
    sample.add_argument("--seed", type=int, choices=SEEDS, default=11)
    sample.add_argument("--step", type=int, choices=STEPS, default=STEPS[-1])
    sample.add_argument("--n", type=int, default=4)
    sample.add_argument("--sample-seed", type=int, default=1981)
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.action == "train":
        prepare()
        jobs = [(f, g, s) for f in FAMILIES for g in GROUPS for s in SEEDS]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(train_run, jobs))
    else:
        if args.n < 1:
            parser.error("--n must be positive")
        run = load_run(args.family, args.bmd, args.seed, args.step)
        raw = run.sample(args.n, args.sample_seed)
        manifest = json.loads((OUT / "transform.json").read_text())
        values = raw * np.array(manifest["sd"]) + np.array(manifest["center"])
        print(pd.DataFrame(values, columns=manifest["panel"]).to_csv(index=False), end="")


if __name__ == "__main__":
    main()
