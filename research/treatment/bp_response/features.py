"""Describe the union of measured features in the released matrices before any common filter."""

import argparse
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from counts import read, scores
from headers import files, header, save


def totals(folder):
    meta = files(folder)
    available = Counter()
    nonempty = Counter()
    detection = Counter()
    counts = Counter()
    data = []
    for i, r in enumerate(meta.itertuples()):
        path = folder / (r.sha256 + ".csv")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r.sha256
        labels = header(path)
        cells = read(path, labels)
        total, detected, mt, ok = scores(cells, labels)
        strict = (detected > 200) & (detected < 2500) & (mt < 0.2)
        available.update(labels)
        present = np.count_nonzero(cells, axis=0)
        nonempty.update([k for k, c in zip(labels, present, strict=True) if c])
        detection.update(dict(zip(labels, present, strict=True)))
        counts.update(dict(zip(labels, cells.sum(axis=0), strict=True)))
        data.append(
            pd.DataFrame(
                {"counts": total, "genes": detected, "inclusive": ok, "strict": strict}
            )
        )
        print("checked", i + 1, flush=True)
        del cells
    result = pd.concat(data, ignore_index=True)
    whole = (len(available), sum(v > 0 for v in nonempty.values()))
    assert whole[1] == sum(v > 0 for v in counts.values())
    row = {
        "header_union": whole[0],
        "observed_union": whole[1],
        "reported_features": 25193,
        "in_2_cells": sum(v >= 2 for v in detection.values()),
        "in_3_cells": sum(v >= 3 for v in detection.values()),
        "in_5_cells": sum(v >= 5 for v in detection.values()),
        "header_all_files": sum(v == len(meta) for v in available.values()),
        "observed_all_files": sum(v == len(meta) for v in nonempty.values()),
    }
    summary = []
    for key, x in [
        ("raw", result),
        ("inclusive", result[result.inclusive]),
        ("strict", result[result.strict]),
    ]:
        summary.append(
            {
                "profile": key,
                "cells": len(x),
                "median_detected": x.genes.median(),
                "median_counts": x.counts.median(),
            }
        )
    return pd.DataFrame([row]), pd.DataFrame(summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for key, frame in zip(["features", "medians"], totals(args.folder), strict=True):
        save(key, frame, args.write)
        print(frame.to_string(index=False))
