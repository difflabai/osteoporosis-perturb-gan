"""Fit the ALZ reference generators on early Kunshan hip-fracture discharges."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from registry import HERE, inputs, training

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from fit_joint import fit_joint, restore_draws  # noqa: F401
from train import check_pypi, load_formulation


def archive(variant, seed):
    return HERE / "weights" / f"{variant}-{seed}.npz"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    data = inputs(training(a.cache))
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [
            pool.submit(fit_joint, *data, v, s, archive(v, s), a.write)
            for v, s in itertools.product(spec["variants"], spec["seeds"])
        ]
        for f in futures:
            f.result()
