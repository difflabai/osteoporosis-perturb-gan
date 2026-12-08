"""Fit or independently refit both Finnish alignment classes."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from source import HERE, development, inputs, table

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from fit_joint import fit_joint, restore_draws  # noqa: F401
from train import check_pypi, load_formulation


def archive(cls, variant, seed):
    return HERE / "weights" / f"alignment-{cls}-{variant}-{seed}.npz"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    d = development(a.cache)
    table(d, "development.csv", a.write)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = []
        for cls, v, s in itertools.product((0, 1), spec["variants"], spec["seeds"]):
            jobs.append(
                pool.submit(
                    fit_joint, *inputs(d, cls), v, s, archive(cls, v, s), a.write
                )
            )
        for job in jobs:
            job.result()
