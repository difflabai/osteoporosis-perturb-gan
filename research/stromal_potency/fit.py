"""Train the two shared ALZ ParticleGAN settings on donor-level lab measurements."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cohort import HERE, training

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint, restore_draws  # noqa: F401
from train import check_pypi, load_formulation


def archive(variant, seed):
    return HERE / "weights" / f"{variant}-{seed}.npz"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    data = training(args.cache)
    print("Verified ParticleGAN", spec["release"], spec["recipe"], flush=True)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(
                fit_joint, *data, variant, seed, archive(variant, seed), args.write
            )
            for variant, seed in itertools.product(spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()
