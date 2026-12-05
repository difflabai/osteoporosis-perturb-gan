"""Check that reserved outcomes and arm labels cannot change a fold's training arrays."""

import numpy as np
from cohort import FEATURES
from data import participants
from model import fold_data


def verify_separation():
    data = participants()
    np.testing.assert_array_equal(data.arm.to_numpy(), data.group.eq(3).to_numpy())
    if data.key.duplicated().any():
        raise ValueError("one study identifier mapped to multiple patients")
    for fold in range(5):
        held = data.fold.eq(fold)
        changed = data.copy()
        changed["arm"] = 1 - changed.arm
        if "outcome" in changed:
            changed.loc[held, "outcome"] = -1000.0
        else:
            changed.loc[held, "time"] = 1.0
            changed.loc[held, "fracture"] = 1.0
        original = fold_data(data, fold)
        altered = fold_data(changed, fold)
        assert set(original[3].key).isdisjoint(original[4].key)
        for before, after in zip(original[:3], altered[:3]):
            np.testing.assert_array_equal(before, after)
        changed.loc[held, FEATURES[0]] += 500.0
        shifted = fold_data(changed, fold)
        np.testing.assert_array_equal(original[0], shifted[0])
        np.testing.assert_array_equal(original[1], shifted[1])
        assert not np.array_equal(original[2], shifted[2])


def verify_survival():
    from cohort import HORIZON, training_outcome
    from reproduce import ipcw
    import pandas as pd

    frame = pd.DataFrame(
        dict(time=[10, 20, 20, 30, 2000, 1800, 2500], fracture=[1, 0, 1, 1, 0, 1, 1])
    )

    def risk(group):
        times = group.time.to_numpy()
        events = group.fracture.to_numpy(dtype=bool)
        at = np.unique(times[events & (times <= HORIZON)])
        return 1 - np.prod(
            [1 - ((times == s) & events).sum() / (times >= s).sum() for s in at]
        )

    n = len(frame)
    direct = [n * risk(frame) - (n - 1) * risk(frame.drop(i)) for i in frame.index]
    np.testing.assert_allclose(training_outcome(frame), direct, atol=1e-12)
    event, weights = ipcw(frame, frame)
    np.testing.assert_array_equal(event, [True, False, True, True, False, False, False])
    np.testing.assert_allclose(weights, [1, 0, 1, 1.2, 1.2, 1.2, 1.2])


if __name__ == "__main__":
    verify_survival()
    verify_separation()
    print("Verified separation in all five participant folds.")
