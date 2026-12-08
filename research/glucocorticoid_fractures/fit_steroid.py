"""Refit the source trial's two marginal distributions for each randomized arm."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from source import ARMS, HERE, SITES, read, training

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def archive(site, arm, variant, seed):
    return HERE / "weights" / f"{site}-{arm}-{variant}-{seed}.npz"


def run(counts, site, arm, variant, seed, write):
    raw, labels, digest = training(counts)
    fit_joint(
        raw, labels, digest, variant, seed, archive(site, arm, variant, seed), write
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    rows = read(a.cache)
    print("Verified", spec["recipe"], spec["release"], flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(run, rows[site, arm], site, arm, v, s, a.write)
            for site, arm, v, s in itertools.product(
                SITES, ARMS, spec["variants"], spec["seeds"]
            )
        ]
        for job in jobs:
            job.result()
