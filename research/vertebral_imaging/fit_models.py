"""Fit a joint distribution of the three measurements in each spine-reading class."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from inputs import HERE, class_data, cohorts

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def fit(cache, label, variant, seed, write):
    train, _ = cohorts(cache)
    raw, ids, digest = class_data(train, label)
    fit_joint(
        raw,
        ids,
        digest,
        variant,
        seed,
        HERE / "weights" / f"class{label}-{variant}-{seed}.npz",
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
    train, target = cohorts(a.cache)
    print(
        "PyPI",
        spec["release"],
        spec["recipe"],
        "development",
        train.positive.value_counts().to_dict(),
        "reserved",
        len(target),
        flush=True,
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, a.cache, *job, a.write)
            for job in itertools.product((0, 1), spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()
