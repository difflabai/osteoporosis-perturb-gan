"""Post hoc symbol audit, always keeping the frozen exact-symbol comparison."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from datasets_geo import CENT, ENRICH, EPISODES, EST, series, verify
from measure import draw_indices, stats
from reference import HERE, RESORPTION, save

HASH = "806c55f9a3527fe220c9d99846677181534529f1231c76e97c015eaa51b96eed"
PAIR = {"OCSTAMP": ("C20orf123", "HGNC:16116"), "DCSTAMP": ("TM7SF4", "HGNC:18549")}


def verify_keys(h):
    old = h.loc[h.status.eq("Approved"), ["symbol", "prev_symbol", "hgnc_id"]].copy()
    old.prev_symbol = old.prev_symbol.str.split("|", regex=False)
    old = old.explode("prev_symbol")
    for key, (past, ident) in PAIR.items():
        seen = old.loc[old.prev_symbol.eq(past)]
        if (
            len(seen) != 1
            or seen.symbol.item() != key
            or seen.hgnc_id.item() != ident
            or past in set(h.symbol)
        ):
            raise ValueError("Unverified previous symbol " + past)


def mapped(keys):
    keep = []
    for k in RESORPTION:
        found = set([k] + ([PAIR[k][0]] if k in PAIR else [])) & set(keys)
        if len(found) != 1:
            raise ValueError("Ambiguous or missing " + k)
        keep.append(found.pop())
    if len(set(keep)) != 8:
        raise ValueError("Coverage")
    return keep


def values(x, y, panel):
    v = x[panel].mean(axis=1).to_numpy()
    c, t = draw_indices(y)
    return np.vstack([stats(v[None, y == 0], v[None, y == 1]), stats(v[c], v[t])])


def analyse(folder, write):
    verify(folder)
    f = folder.parent / "hgnc_complete_set.txt"
    if hashlib.sha256(f.read_bytes()).hexdigest() != HASH:
        raise ValueError("Dictionary")
    verify_keys(pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False))
    rows = []
    for k in (CENT, ENRICH, EST):
        x, y = series(folder, k)
        x, y = x.loc[y != 2], y[y != 2]
        label = EPISODES[k]
        reference = pd.read_csv(HERE / (label + ".csv"), float_precision="round_trip")
        fixed = reference[
            (reference.scope == "all")
            & (reference.score == "resorption")
            & (reference.contrast == "treatment")
        ].iloc[0]
        direct = [s for s in RESORPTION if s in x]
        six = [s for s in RESORPTION if s not in PAIR]
        full = mapped(x.columns)
        previous = values(x, y, direct)
        np.testing.assert_allclose(
            previous[0], fixed[["difference", "hedges_g", "lower_rate"]].to_numpy(float)
        )
        checks = {"exact": direct, "shared six": six, "all eight": full}
        checks.update(
            {"omit " + s: full[:i] + full[i + 1 :] for i, s in enumerate(RESORPTION)}
        )
        for tag, panel in checks.items():
            measured = values(x, y, panel)
            row = {
                "series": k,
                "reference": label,
                "check": tag,
                "included": " ".join(panel),
                "active": int(sum(y)),
                "controls": len(y) - int(sum(y)),
            }
            for name, v in [
                ("difference", measured[:, 0]),
                ("lower_rate", measured[:, 2]),
                ("vs_exact", measured[:, 2] - previous[:, 2]),
            ]:
                row[name] = v[0]
                row[name + "_low"], row[name + "_high"] = np.quantile(
                    v[1:], [0.025, 0.975]
                )
            rows.append(row)
    report = pd.DataFrame(rows)
    save("symbol_check.csv", report, write)
    print(
        report.loc[
            ~report.check.str.startswith("omit"),
            [
                "reference",
                "check",
                "lower_rate",
                "lower_rate_low",
                "lower_rate_high",
                "vs_exact",
            ],
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    analyse(args.folder, args.write)
