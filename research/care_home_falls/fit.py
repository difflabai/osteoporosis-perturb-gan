"""Train the twelve-year cohort's four resident-disjoint chronological folds."""

import argparse
import itertools
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cohort import HERE, split

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import fit_joint
from train import check_pypi, load_formulation


def fit(cache, fold, setting, seed, write):
    train, _, _, raw, digest = split(cache, fold)
    fit_joint(
        raw,
        train.index.to_numpy(),
        digest,
        setting,
        seed,
        HERE / "weights" / f"{fold}-{setting}-{seed}.npz",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--fold", type=int, choices=range(4))
    p.add_argument("--setting", choices=["primary", "challenger"])
    p.add_argument("--seed", type=int, choices=[22, 251])
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    print(f"Verified PyPI {spec['release']} and ALZ {spec['recipe']}", flush=True)
    jobs = itertools.product(
        range(4) if a.fold is None else [a.fold],
        [a.setting] if a.setting else spec["variants"],
        [a.seed] if a.seed else spec["seeds"],
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        pending = [pool.submit(fit, a.cache, *job, a.write) for job in jobs]
        for future in pending:
            future.result()
