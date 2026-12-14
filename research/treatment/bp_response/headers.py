"""Audit the group information in public matrix headers without using expression values."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from cache import GROUPS, HERE


def files(folder):
    x = (
        pd.read_csv(folder / "index.csv")
        .sort_values(["group", "sha256"])
        .reset_index(drop=True)
    )
    assert x.groupby("group").size().to_dict() == GROUPS and x.sha256.is_unique
    assert x.sha256.str.fullmatch("[a-f0-9]{64}").all()
    return x


def header(file):
    with file.open() as f:
        cols = (
            next(s for s in f if not s.startswith("#") and s.strip()).strip().split(",")
        )
    assert cols[0] == "Cell_Index" and len(set(cols)) == len(cols)
    return cols[1:]


def columns(x, folder):
    sets = [set(header(folder / (r.sha256 + ".csv"))) for r in x.itertuples()]
    return sets, sorted(set.intersection(*sets))


def summarize(x, sets):
    joint = set.intersection(*sets)
    union = set.union(*sets)
    n = np.array(list(map(len, sets)))
    y = x.group.to_numpy()
    # Leave each donor out. Choose the nearest width, majority label among ties.
    correct = []
    for i, w in enumerate(n):
        d = np.abs(n.astype(float) - w)
        d[i] = np.inf
        choices, counts = np.unique(y[d == d.min()], return_counts=True)
        winners = choices[counts == counts.max()]
        correct.append(len(winners) == 1 and winners[0] == y[i])
    groups = {}
    for g in GROUPS:
        idx = np.flatnonzero(y == g)
        groups[g] = sets[idx[0]]
        assert all(sets[j] == groups[g] for j in idx)
    out = []
    for g, names in groups.items():
        other = set.union(*(v for k, v in groups.items() if k != g))
        out.append(
            {
                "group": g,
                "files": int((y == g).sum()),
                "symbols": len(names),
                "group_only": len(names - other),
                "shared": len(joint),
                "union": len(union),
                "correct_by_width": int(np.sum(np.asarray(correct)[y == g])),
                "sorted_symbols_sha256": hashlib.sha256(
                    "\n".join(sorted(names)).encode()
                ).hexdigest(),
            }
        )
    return pd.DataFrame(out)


def save(name, frame, write):
    p = HERE / (name + ".csv")
    if write:
        frame.to_csv(p, index=False, float_format="%.10g")
    else:
        pd.testing.assert_frame_equal(
            frame.reset_index(drop=True),
            pd.read_csv(p, keep_default_na=False, na_values=[""]),
            check_dtype=False,
            rtol=1.0e-6,
            atol=1.0e-8,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    x = files(a.folder)
    cols, joint = columns(x, a.folder)
    result = summarize(x, cols)
    save("headers", result, a.write)
    print(result.drop(columns=["sorted_symbols_sha256"]).to_string(index=False))
