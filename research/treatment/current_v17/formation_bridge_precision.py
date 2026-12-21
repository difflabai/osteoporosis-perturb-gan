"""Is the selected measurement sensitive to concentration rounding?"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_bridge_checks as checkup
    from formation_bridge_checks import (
        MODES,
        P,
        check_inputs,
        line_means,
        matches,
        panel,
        publish,
        r,
        ranks,
        shared,
    )
require_local(checkup, r)


def rounded(t, um):
    if (
        not t.pert_dose.gt(0).all()
        or not t.sig_id.is_unique
        or not np.isfinite(um)
        or um <= 0
    ):
        raise ValueError("Missing concentration or repeated experiment")
    ok = t[np.abs(np.log2(t.pert_dose / um)).round(11) <= 1].copy()
    a = ok.pert_dose.map(lambda z: float(format(z, ".3g"))).astype(float)
    b = ok.assign(label=a, distance=np.abs(np.log2(a / um)).round(11))
    b = b.sort_values(["cell_iname", "distance", "label", "sig_id"])
    return b[b.label.eq(b.groupby("cell_iname").label.transform("first"))]


def rank_table(x, weights, keys, label, tags):
    score = r.unit(x) @ r.unit(weights).T
    if len(keys) < 2 or not keys.is_unique:
        raise ValueError("Unpaired panel")
    rows = []
    for k, method in enumerate(MODES):
        places = ranks(score[:, k], keys)
        for pos, key in enumerate(keys):
            if key in tags:
                rows.append(
                    dict(
                        **label,
                        state=method,
                        key=key,
                        n=len(keys),
                        score=score[pos, k],
                        rank=places[pos],
                    )
                )
    return rows


def run(folder, check):
    checkup.br.frozen()
    truth = panel().set_index("key", verify_integrity=True)
    keys = truth[truth.near].index
    warnings = keys[truth.loc[keys].outcome.eq("pass")]
    if len(warnings) != 2:
        raise ValueError("Unexpected warnings")
    full, names, w = shared(keys)
    ix = full.columns.get_indexer(names)
    meta, x, genes = check_inputs(folder, keys)
    lm = genes.get_indexer(full.columns)
    if (lm < 0).any():
        raise ValueError("Missing landmark")
    result = []
    used = []
    for rule, method in [("recorded", matches), ("rounded", rounded)]:
        base = []
        changed = {}
        for key in keys:
            sub = meta[meta.key.eq(key)]
            for tag, dose in [("reference", 3.0), ("study", truth.at[key, "uM"])]:
                if pd.isna(dose):
                    continue
                current = method(sub, dose)
                if current.empty:
                    if tag == "reference":
                        raise ValueError("Lost original drug")
                    continue
                used.append(
                    current[["sig_id", "key", "cell_iname", "pert_dose"]].assign(
                        rule=rule, pool=tag, target=dose
                    )
                )
                lines = line_means(current, x, lm).iloc[:, ix]
                if tag == "reference":
                    base.append(lines.assign(key=key).set_index("key", append=True))
                else:
                    changed[key] = lines.to_numpy().mean(axis=0)
        ref = pd.concat(base)
        matrix = ref.groupby("key").mean().loc[keys].to_numpy()
        all_drugs = rank_table(
            matrix, w, keys, {"rule": rule, "check": "all", "line": ""}, keys
        )
        if rule == "recorded":
            for j, mode in enumerate(MODES):
                v = r.unit(full.to_numpy()[:, ix]) @ r.unit(w[j])
                np.testing.assert_allclose(
                    v,
                    [a["score"] for a in all_drugs if a["state"] == mode],
                    rtol=0,
                    atol=1e-11,
                )
        result.extend(all_drugs)
        for key, z in changed.items():
            mod = matrix.copy()
            mod[keys.get_loc(key)] = z
            result.extend(
                rank_table(
                    mod, w, keys, {"rule": rule, "check": "study", "line": ""}, [key]
                )
            )
        for cell, g in ref.groupby("cell_iname", sort=True):
            one = g.droplevel("cell_iname")
            if len(one) >= 5 and set(warnings) <= set(one.index):
                result.extend(
                    rank_table(
                        one.to_numpy(),
                        w,
                        one.index,
                        {"rule": rule, "check": "line", "line": cell},
                        one.index,
                    )
                )
    tab = pd.DataFrame(result)
    publish(
        P / "precision.csv",
        tab.merge(truth[["name", "outcome"]], on="key", validate="m:1"),
        check,
    )
    publish(P / "precision_sources.csv.gz", pd.concat(used, ignore_index=True), check)
    print("Scored", len(tab), "ranks", tab.line.unique())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    run(**vars(parser.parse_args()))
