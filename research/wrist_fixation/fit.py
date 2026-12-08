"""Fit or reproduce all three procedure-specific models on development people."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cohort import ARMS, HERE, training

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint, restore_draws  # noqa: F401
from train import check_pypi, load_formulation


def archive(arm, variant, seed):
    return HERE / "weights" / f"{ARMS[arm]}-{variant}-{seed}.npz"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    data = training(args.cache)
    print("Verified PyPI release", spec["release"], spec["recipe"], flush=True)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [
            pool.submit(fit_joint, *data[a], v, s, archive(a, v, s), args.write)
            for a, v, s in itertools.product(ARMS, spec["variants"], spec["seeds"])
        ]
        for future in futures:
            future.result()
