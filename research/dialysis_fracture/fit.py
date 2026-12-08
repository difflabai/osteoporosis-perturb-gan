"""Fit separate fracture distributions for the two six-month exposure groups."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from data import HERE, inputs, landmark, records

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from fit_joint import fit_joint, restore_draws  # noqa: F401
from train import check_pypi, load_formulation


def archive(cls, variant, seed):
    return HERE / "weights" / f"arm-{cls}-{variant}-{seed}.npz"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    dev = landmark(records(a.cache, "development"))
    print(dev.groupby("treated").agg({"known": "sum", "case": "sum"}), flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(
                fit_joint,
                *inputs(dev, cls),
                variant,
                seed,
                archive(cls, variant, seed),
                a.write,
            )
            for cls, variant, seed in itertools.product(
                (0, 1), spec["variants"], spec["seeds"]
            )
        ]
        for job in jobs:
            job.result()
