"""Fit or independently reproduce all frozen joint models."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from inputs import HERE, training

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def weight(variant, seed):
    return HERE / "weights" / f"{variant}-{seed}.npz"


def run(data, variant, seed, write):
    raw, ids, digest = data
    fit_joint(raw, ids, digest, variant, seed, weight(variant, seed), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    print("Verified PyPI", spec["release"], spec["recipe"], flush=True)
    data = training(a.cache)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        tasks = [
            pool.submit(run, data, v, s, a.write)
            for v, s in itertools.product(spec["variants"], spec["seeds"])
        ]
        for task in tasks:
            task.result()
