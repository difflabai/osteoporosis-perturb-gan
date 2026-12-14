"""Recreate the fitted coordinates and all eligible gene measurements."""

import numpy as np

from inputs import get_data, spaces
from v17 import HERE

BASE = HERE


def setups(folder):
    x, meta = get_data(folder)
    idx = meta.day.isin([0, 9]).to_numpy()
    for s in spaces(folder):
        assert np.array_equal(s.donor, meta.donor.to_numpy()[idx])
        mask = meta.donor.isin(s.train).to_numpy()
        xx = x.loc[:, s.genes].values
        z = (xx - xx[mask].mean(0)) @ s.dual
        yield s, x, z, mask, idx
