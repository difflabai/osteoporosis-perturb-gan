"""Cross-check the published figures and learn only within the same outcome.

The workbook does not supply record IDs across sheets. Never assume that the
same row or cell position identifies the same person across measurements.
"""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import mannwhitneyu, t

HERE = Path(__file__).resolve().parent
HASH = "1e8b89bd6b72cff679f2a10145b19f95a91cd333b7d06a8bd03844c3d281369e"
ARMS = ("Control", "D+Q")
SITES = {"Radius": "a", "FN": "b", "LS": "c"}
PANELS = (
    ("CTx", 20, "a"),
    ("CTx", 2, "b"),
    ("CTx", 4, "c"),
    ("P1NP", 2, "e"),
    ("P1NP", 4, "f"),
    ("P1NP", 20, "d"),
    *((site, 20, letter) for site, letter in SITES.items()),
)
METHODS = ("zero", "common", "half", "unpooled")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Unexpected trial supplement")
    b = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        return {
            sheet.title: list(sheet.values)
            for sheet in b
            if sheet.title.startswith(
                ("Fig. 3", "Fig. 4", "Fig. 5", "Extended_Fig. 4", "Extended_Fig. 5")
            )
        }
    finally:
        b.close()


def pair(tables, sheet, col, tag=None, stratum=None):
    rows = tables[sheet]
    idx = 1
    if tag:
        assert rows[idx][col : col + 2] == (tag, tag)
        idx += 1
    if stratum:
        assert rows[idx][col : col + 2] == (stratum, stratum)
        idx += 1
    assert rows[idx][col : col + 2] == ARMS
    data = []
    for j in [col, col + 1]:
        x = np.array(
            [row[j] for row in rows[idx + 1 :] if row[j] is not None], dtype=float
        )
        assert len(x) > 2 and np.isfinite(x).all()
        data.append(x)
    return tuple(data)


def read(tables, endpoint, week, letter, assay):
    # Return all, upper third, and lower two thirds. Each is (control, D+Q).
    if endpoint in SITES:
        assert assay == "5" and week == 20
        tag = endpoint + " BMD"
        whole = pair(tables, "Extended_Fig. 4" + letter, 0, tag)
        s = "Fig. 5" + letter
        return (
            whole,
            pair(tables, s, 0, tag, "p16 T3"),
            pair(tables, s, 3, tag, "p16 T1/T2"),
        )
    whole = pair(tables, "Fig. 3" + letter, 0)
    if assay == "5":
        base, label = "Fig. 4", "p16"
    else:
        assert assay == "1+5"
        base, label = "Extended_Fig. 5", "p16_Sharp"
    a, c = ("a", "c") if endpoint == "P1NP" else ("b", "d")
    index = {2: 0, 4: 3, 20: 6}[week]
    tag = f"{week} week"
    return (
        whole,
        pair(tables, base + a, index, tag, label + " T3"),
        pair(tables, base + c, index, tag, label + " T1/T2"),
    )


def overlap(x, y, tolerance):
    # Find the largest one-to-one multiset match. No individual linkage.
    fail = np.abs(x[:, None] - y) > tolerance
    i, j = linear_sum_assignment(fail.astype(int))
    return int((~fail[i, j]).sum())


def compare(whole, hi, lo):
    result = []
    for label, x, h, l in zip(ARMS, whole, hi, lo, strict=True):
        z = np.concatenate([h, l])
        result.append(
            {
                "arm": label,
                "overall": len(x),
                "strata": len(z),
                "match_1e_6": overlap(x, z, 1e-6),
                "match_0_005": overlap(x, z, 0.00500001),
                "match_0_05": overlap(x, z, 0.05000001),
                "mean_change_from_pooling": z.mean() - x.mean(),
            }
        )
    return result


def interval(cells, signs):
    # Independent treatment arms and disjoint strata within one endpoint.
    diff = np.dot([v.mean() for v in cells], signs)
    variances = np.array([x.var(ddof=1) / len(x) for x in cells])
    df = variances.sum() ** 2 / sum(
        q * q / (len(x) - 1) for q, x in zip(variances, cells, strict=True)
    )
    se = np.sqrt(variances.sum())
    bound = t.ppf(0.975, df) * se
    return {
        "estimate": diff,
        "lo": diff - bound,
        "hi": diff + bound,
        "df": df,
        "p": 2 * t.sf(abs(diff) / se, df),
    }


def describe(control, drug):
    return {
        "controls": len(control),
        "treated": len(drug),
        "median_control": np.median(control),
        "median_treated": np.median(drug),
        "median_delta": np.median(drug) - np.median(control),
        "p_rank": mannwhitneyu(
            drug, control, method="asymptotic", alternative="two-sided"
        ).pvalue,
        **interval((control, drug), [-1, 1]),
    }


def leave_out(cells):
    for j, x in enumerate(cells):
        for i, observed in enumerate(x):
            yield (
                j,
                observed,
                tuple(np.delete(v, i) if j == k else v for k, v in enumerate(cells)),
            )


def predict(train, group, arm):
    means = np.array([v.mean() for v in train]).reshape(2, 2)
    sizes = np.array([len(v) for v in train]).reshape(2, 2).sum(axis=1)
    effects = means[:, 1] - means[:, 0]
    common = effects @ sizes / sizes.sum()
    contrasts = np.array([0, common, (common + effects[group]) / 2, effects[group]])
    return means[group].mean() + (arm - 0.5) * contrasts


def check(hi, lo):
    cells = hi + lo
    signs = np.array([-1, 1, 1, -1])
    record = interval(cells, signs)
    record["median_interaction"] = np.dot(list(map(np.median, cells)), signs)
    deltas = []
    errors = []
    for j, y, train in leave_out(cells):
        deltas.append(np.dot([v.mean() for v in train], signs))
        errors.append((predict(train, j // 2, j % 2) - y) ** 2)
    mse = np.mean(errors, axis=0)
    record["delete_min"] = min(deltas)
    record["delete_max"] = max(deltas)
    record["stable"] = min(deltas) * max(deltas) > 0
    record.update({k: v for k, v in zip(METHODS, mse, strict=True)})
    record["gain_over_common"] = 1 - mse[2] / mse[1]
    record["gain_over_zero"] = 1 - mse[2] / mse[0]
    return record


def holm(ps):
    p = np.asarray(ps)
    order = np.argsort(p)
    out = np.empty(len(p))
    out[order] = np.minimum(
        1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    )
    return out


def verify(tab, name, write):
    path = HERE / (name + ".csv")
    csv = tab.to_csv(index=False, float_format="%.9g", lineterminator="\n")
    if write:
        path.write_text(csv)
    elif csv != path.read_text():
        raise ValueError("Difference from saved output " + name)


def main(path, write=False):
    tabs = load(path)
    results, checks, summary = [], [], []
    for assay in ("5", "1+5"):
        for endpoint, week, letter in PANELS:
            if assay != "5" and endpoint in SITES:
                continue
            all_, hi, lo = read(tabs, endpoint, week, letter, assay)
            base = {"variant": assay, "readout": endpoint, "week": week}
            for name, cells in zip(["all", "T3", "T1+T2"], [all_, hi, lo], strict=True):
                if name == "all" and assay != "5":
                    continue
                summary.append({**base, "group": name, **describe(*cells)})
            checks.extend({**base, **row} for row in compare(all_, hi, lo))
            results.append({**base, "n": sum(map(len, hi + lo)), **check(hi, lo)})
    result = pd.DataFrame(results)
    result["p_holm"] = result.groupby("variant").p.transform(holm)
    correct = result.estimate * np.where(result.readout.eq("CTx"), -1, 1) > 0
    result["clears"] = (
        correct
        & result.p_holm.lt(0.05)
        & result.stable
        & result.gain_over_common.gt(0)
        & result.gain_over_zero.gt(0)
    )
    compare_rows = pd.DataFrame(checks)
    verify(result, "interaction", write)
    verify(pd.DataFrame(summary), "effects", write)
    verify(compare_rows, "alignment", write)
    print(
        result[
            [
                "variant",
                "readout",
                "week",
                "n",
                "estimate",
                "lo",
                "hi",
                "p_holm",
                "gain_over_common",
                "gain_over_zero",
                "clears",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print("Arms mismatched beyond 0.005 percentage points")
    print(
        compare_rows[
            compare_rows.match_0_005.lt(compare_rows[["overall", "strata"]].max(axis=1))
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    main(a.source, a.write)
