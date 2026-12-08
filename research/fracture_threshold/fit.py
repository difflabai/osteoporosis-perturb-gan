"""Fit or exactly replay the ALZ formulation on patients outside the held bandwidth."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cohort import HERE, training

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from fit_joint import fit_joint, restore_draws  # noqa: F401
from train import check_pypi, load_formulation


def archive(setting, seed):
    return HERE / "weights" / f"fracture-{setting}-{seed}.npz"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    raw, ids, digest, *_ = training(args.cache)
    print(
        spec["release"], spec["recipe"], len(ids), "training participants", flush=True
    )
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [
            pool.submit(
                fit_joint,
                raw,
                ids,
                digest,
                setting,
                seed,
                archive(setting, seed),
                args.write,
            )
            for setting, seed in itertools.product(spec["variants"], spec["seeds"])
        ]
        for f in futures:
            f.result()
