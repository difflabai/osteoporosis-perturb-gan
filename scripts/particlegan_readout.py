"""Common generator readouts on standardized training-probe ranks."""
from functools import partial

import numpy as np

from long_generators import load_run
from particlegan_host import ARMS, STATES, restore


MODELS = ("split_linear", *ARMS, "energy_mlp", "vae")
READOUTS = ("final", "late", "late_calibrated")
RANK_TOL = 1e-6


def sampler(model, group, seed, step):
    if model in ARMS:
        return partial(restore(model, group, seed, step).sample, group)
    family = "particlegan" if model == "split_linear" else model
    return load_run(family, group, seed, step).sample


def mixture(samplers, n, seed):
    # Assign the remainder to the earliest states so that sample counts differ by at most one.
    count, remainder = divmod(n, len(samplers))
    return np.concatenate([fn(count + int(i < remainder), seed + i)
                           for i, fn in enumerate(samplers) if count or i < remainder])


def fit_calibration(generated, training):
    gen = generated.astype(np.float64)
    spread = gen.std(axis=0, ddof=1)
    scale = np.divide(training.std(axis=0, ddof=1), spread, out=np.zeros_like(spread),
                      where=spread > 1e-8)
    intercept = training.mean(axis=0) - scale * gen.mean(axis=0)
    return dict(scale=scale.tolist(), intercept=intercept.tolist())


def calibrate(z, coefficients, transform):
    center, sd = np.asarray(transform["center"]), np.asarray(transform["sd"])
    adjusted = z * np.asarray(coefficients["scale"]) + np.asarray(coefficients["intercept"])
    return np.clip(adjusted, -center / sd, (1-center) / sd)


def ranks(z, transform, bounded=False):
    values = np.asarray(transform["center"]) + z * np.asarray(transform["sd"])
    if not np.isfinite(values).all():
        raise ValueError("Non-finite decoded probe rank")
    if bounded:
        if np.any((values < -RANK_TOL) | (values > 1+RANK_TOL)):
            raise ValueError("Bounded readout violated the probe rank range")
        values = np.clip(values, 0., 1.)
    return values
