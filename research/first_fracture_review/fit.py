"""Train the four source folds with the published ParticleGAN wheel and ALZ recipe."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cohort import HERE, split

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def fit(cache, fold, variant, seed, write):
    train, _, labels, raw, digest = split(cache, fold)
    fit_joint(
        raw,
        train.index[labels.known].to_numpy(),
        digest,
        variant,
        seed,
        HERE / "weights" / f"{fold}-{variant}-{seed}.npz",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    print("Verified", spec["release"], spec["recipe"], flush=True)
    jobs = itertools.product(range(4), spec["variants"], spec["seeds"])
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [pool.submit(fit, a.cache, *job, a.write) for job in jobs]
        for future in futures:
            future.result()
