"""Train or independently reproduce the three frozen ALZ-formulation model families."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cohort_data import HERE, training

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def weights(group, variant, seed):
    return HERE / "weights" / f"{group}-{variant}-{seed}.npz"


def fit(data, group, variant, seed, write):
    fit_joint(*data, variant, seed, weights(group, variant, seed), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    data = training(a.cache)
    print(
        "Verified release",
        spec["release"],
        spec["recipe"],
        {k: len(v[0]) for k, v in data.items()},
        flush=True,
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        tasks = [
            pool.submit(fit, data[g], g, v, s, a.write)
            for g, v, s in itertools.product(data, spec["variants"], spec["seeds"])
        ]
        for t in tasks:
            t.result()
