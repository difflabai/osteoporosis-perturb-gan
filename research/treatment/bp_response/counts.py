"""Sum public PBMC counts within donors and keep the derived matrices in a local cache."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from headers import columns, files, header, save, summarize

POS = [
    "LST1",
    "S100A8",
    "S100A9",
    "FCN1",
    "CD14",
    "CTSS",
    "LILRB1",
    "TYROBP",
    "MS4A7",
    "FCGR3A",
]
NEG = ["CD3D", "CD3E", "TRAC", "MS4A1", "CD79A", "NKG7", "GNLY"]
QUALITY = ["log_cells", "detected", "log_counts", "mt_fraction", "enrichment"]


def read(f, labels):
    """BD export. The first field indexes a cell within this file."""
    n = f.stat().st_size // (2 * len(labels)) + 1
    a = np.empty((n, len(labels)), dtype=np.int32)
    with f.open() as h:
        for row in h:
            if row.startswith("Cell_Index,"):
                break
        i = 0
        seen = set()
        for row in h:
            if not row.strip():
                continue
            k, _, v = row.partition(",")
            assert k not in seen
            seen.add(k)
            z = np.fromstring(v, sep=",", dtype=np.int32)
            assert len(z) == len(labels) and z.min() >= 0
            a[i] = z
            i += 1
    assert i > 0
    return a[:i]


def scores(x, genes):
    tot = x.sum(axis=1)
    detected = np.count_nonzero(x, axis=1)
    mt = np.array([g.upper().startswith("MT-") for g in genes])
    assert mt.sum() > 0
    pct = x[:, mt].sum(axis=1) / np.maximum(1, tot)
    ok = (detected >= 200) & (detected <= 2500) & (pct <= 0.20)
    return tot, detected, pct, ok


def enrichment(x, genes):
    lookup = pd.Index(genes)
    tot = x.sum(axis=1)

    def avg(symbols):
        good = lookup.intersection(symbols)
        assert len(good) >= len(symbols) - 1
        t = x[:, lookup.get_indexer(good)]
        return np.log1p(10000 * t / np.maximum(1, tot[:, None])).mean(axis=1)

    return avg(POS) - avg(NEG)


def strongest(ok, signal):
    ids = np.flatnonzero(ok)
    order = np.argsort(-signal[ids], kind="stable")
    return ids[order[: int(np.ceil(len(ids) / 5))]]


def process(raw, labels, genes):
    total, detected, mito, ok = scores(raw, labels)
    idx = pd.Index(labels).get_indexer(genes)
    assert (idx >= 0).all()
    x = raw[:, idx]
    _, _, _, shared = scores(x, genes)
    signal = enrichment(x, genes)
    high = strongest(ok, signal)
    strict = (detected > 200) & (detected < 2500) & (mito < 0.20)
    quality = {
        "equal_200": int(((detected == 200) & ok).sum()),
        "equal_2500": int(((detected == 2500) & ok).sum()),
        "equal_20pct": int(((mito == 0.20) & ok).sum()),
        "strict": int(strict.sum()),
        "all_cells": len(x),
        "empty": int((total == 0).sum()),
        "below_200": int(((total > 0) & (detected < 200)).sum()),
        "above_2500": int((detected > 2500).sum()),
        "mt_excluded": int(
            ((detected >= 200) & (detected <= 2500) & (mito > 0.20)).sum()
        ),
        "kept": int(ok.sum()),
        "enriched": len(high),
        "common_filter": int(shared.sum()),
        "log_cells": np.log(ok.sum()),
        "detected": np.median(detected[ok]),
        "log_counts": np.log(np.median(total[ok])),
        "mt_fraction": np.median(mito[ok]),
        "enrichment": signal[ok].mean(),
        "fraction_common": x[ok].sum() / total[ok].sum(),
    }
    assert sum(
        quality[k] for k in ["empty", "below_200", "above_2500", "mt_excluded", "kept"]
    ) == len(x)
    assert len(high) > 0 and shared.any()
    sums = {
        k: x[rows].sum(axis=0)
        for k, rows in [
            ("primary", ok),
            ("strict", strict),
            ("unfiltered", total > 0),
            ("enriched", high),
            ("common_qc", shared),
        ]
    }
    return quality, sums, x[ok]


def aggregate(folder, write):
    x = files(folder)
    sets, genes = columns(x, folder)
    save("headers", summarize(x, sets), False)
    assert len(genes) == 19316
    rows = []
    tmp = folder / "local"
    tmp.mkdir(exist_ok=True)
    inputs = hashlib.sha256((folder / "index.csv").read_bytes()).hexdigest()
    profiles = []
    for i, r in enumerate(x.itertuples()):
        path = folder / (r.sha256 + ".csv")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r.sha256
        names = header(path)
        stats, counts, cells = process(read(path, names), names, genes)
        profiles.append(counts)
        rows.append({"group": r.group, **stats})
        # Intermediate data stay outside the repository, in the local matrix cache.
        part = tmp / f"stage{i}.npy"
        np.save(part, cells, allow_pickle=False)
        part.replace(tmp / f"accepted{i}.npy")
        print("aggregated", i + 1, flush=True)
    qc = pd.DataFrame(rows)
    rng = np.random.default_rng(12505)
    ns = min(200, int(qc.kept.min()))
    for i in np.argsort(x.sha256):
        cells = np.load(tmp / f"accepted{i}.npy", allow_pickle=False, mmap_mode="r")
        profiles[i]["downsample"] = cells[
            rng.choice(len(cells), ns, replace=False)
        ].sum(axis=0)
    qc["downsample"] = ns
    aggregate = qc.groupby("group")
    totals = aggregate[
        [
            "all_cells",
            "empty",
            "below_200",
            "above_2500",
            "mt_excluded",
            "kept",
            "enriched",
            "common_filter",
            "downsample",
        ]
    ].sum()
    totals["n"] = aggregate.size()
    totals["sd_kept"] = aggregate.kept.std()
    summary = pd.concat(
        [totals, aggregate[[*QUALITY, "fraction_common"]].median()], axis=1
    ).reset_index()
    save("quality", summary, write)
    bounds = (
        aggregate[["kept", "equal_200", "equal_2500", "equal_20pct", "strict"]]
        .sum()
        .reset_index()
    )
    # From the 17 public entries at the start of the SI appendix.
    bounds["source_counts"] = bounds.group.map(
        {"BP-Failure": 7647, "BP-Success": 8013, "Normal": 7072}
    )
    print(bounds.to_string(index=False))
    save("boundary", bounds, write)
    content = {k: np.stack([p[k] for p in profiles]) for k in profiles[0]}
    assert all(
        z.shape == (17, len(genes)) and (z.sum(axis=1) > 0).all()
        for z in content.values()
    )
    np.savez_compressed(
        tmp / "staged.npz",
        genes=np.array(genes),
        index_sha256=np.array(inputs),
        quality=qc[QUALITY].values,
        **content,
    )
    (tmp / "staged.npz").replace(tmp / "sums.npz")
    print(
        summary[
            [
                "group",
                "n",
                "all_cells",
                "kept",
                "common_filter",
                "detected",
                "fraction_common",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print("all", qc.all_cells.sum(), "kept", qc.kept.sum(), "downsample", ns)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("folder", type=Path)
    a.add_argument("--write", action="store_true")
    args = a.parse_args()
    aggregate(args.folder, args.write)
