"""Fit continuous DXA measurements using the ALZ Unified v17 training settings."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from data import HERE, development

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def fit(cache, setting, seed, write):
    _, _, measured, raw, digest = development(cache)
    fit_joint(
        raw,
        measured.index.to_numpy(),
        digest,
        setting,
        seed,
        HERE / "weights" / f"{setting}-{seed}.npz",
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
    print("Verified", spec["release"], spec["recipe"], flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, a.cache, v, s, a.write)
            for v, s in itertools.product(spec["variants"], spec["seeds"])
        ]
        for j in jobs:
            j.result()
