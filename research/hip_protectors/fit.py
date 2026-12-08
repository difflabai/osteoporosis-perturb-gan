"""Fit and replay the joint resident-use and fall-coverage model across whole homes."""

import argparse
import hashlib
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd
from source import HERE

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation

FOLDS = ("0", "1", "2", "3", "all")


def fit(fold, setting, seed, write):
    rows = pd.read_csv(HERE / "homes.csv")
    if fold != "all":
        rows = rows[(rows.home - 1) % 4 != int(fold)]
    raw = rows[["ever_worn", "fall_coverage"]].to_numpy()
    digest = hashlib.sha256(rows.to_csv(index=False).encode()).hexdigest()
    path = HERE / "weights" / f"{fold}-{setting}-{seed}.npz"
    fit_joint(raw, rows.home.to_numpy(), digest, setting, seed, path, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--fold", choices=FOLDS)
    p.add_argument("--setting", choices=("primary", "challenger"))
    p.add_argument("--seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    print(f"Verified ParticleGAN {spec['release']} and {spec['recipe']}", flush=True)
    jobs = itertools.product(
        [a.fold] if a.fold else FOLDS,
        [a.setting] if a.setting else spec["variants"],
        [a.seed] if a.seed else spec["seeds"],
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [pool.submit(fit, *job, a.write) for job in jobs]
        for future in futures:
            future.result()
