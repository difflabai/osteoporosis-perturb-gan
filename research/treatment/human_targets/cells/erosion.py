"""Check whether a genetic subset of the ParticleGAN signature predicts human bone erosion."""

import argparse
import itertools as it
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path.insert(0, str(WORK / "ffar4"))
from estimate import holm, mse
from freeze import coefficient as ridge
from freeze import data, groups, linear_map, receipt, record, source
from inputs import cohorts
from reconstruct import coefficient, estimates, setups
from v17 import STEPS

FIVE = tuple(sorted(["SPP1", "DKK1", "TNFSF11", "CYP19A1", "NCAM1"]))
PRIMARY = "five_separate_3000"
BASE = ["mean", "SPP1", "markers", "TRAP", "raw", "five_direct", "five_empirical"]


def project(x, w, mask):
    assert x.shape[1] == len(w) == len(mask)
    return x[:, mask] @ w[mask]


def scores(bone, folder, genes=FIVE, prefix="five", singles=("SPP1",)):
    stable = pd.read_csv(HERE.parent / "two_releases.csv.gz")
    assert tuple(sorted(stable.loc[stable.both_5, "gene"])) == FIVE
    x, reference = data(folder, bone)
    record("forecast", receipt(reference), False)
    table = pd.read_csv(WORK / "current_v17/recon_vectors.csv.gz", index_col="gene")
    assert set(singles) <= set(genes) <= set(table.index)
    by_fold = {}
    rows = []
    for (name, tr, te), (s, mat, z, mask, idx) in zip(
        groups(), setups(bone), strict=True
    ):
        assert s.name == name and np.array_equal(s.test, te + 1)
        np.testing.assert_allclose(s.coord, z[idx], rtol=1e-5, atol=1e-5)
        assert mat.columns.equals(x.columns)
        include = x.columns.isin(genes)
        cols = x.columns.get_indexer(genes)
        assert cols.min() >= 0 and include.sum() == len(genes)
        vec = mat.to_numpy(float)
        b = coefficient(z[mask], vec[mask])
        result = {
            "raw": x.loc[:, list(genes)].to_numpy(float),
            **{g: x[g].values for g in singles},
            "markers": reference[name]["markers"],
        }
        day = vec[idx]
        seen = []
        for method, step, w, _ in estimates(s, b, day):
            if method not in ("direct", "empirical", "conditional", "separate"):
                continue
            if step in (0, STEPS[-1]):
                archived = table.loc[x.columns, name + "-" + method].to_numpy()
                np.testing.assert_allclose(w, archived, atol=1e-9, rtol=1e-7)
            key = method if step == 0 else f"{method}_{step}"
            result[prefix + "_" + key] = project(x.values, w, include)
            result["full_" + key] = x.values @ w
            for col, g in zip(cols, genes, strict=True):
                info = {"fold": name, "model": key, "gene": g, "estimated": w[col]}
                for label in [0, 1]:
                    test = np.isin(s.donor, s.test) & (s.labels == label)
                    assert len(set(s.donor[test])) == test.sum() > 0
                    info[f"n{label}"] = int(test.sum())
                    info[f"mean{label}"] = day[test, col].mean()
                info["observed"] = info["mean1"] - info["mean0"]
                info["same_sign"] = bool(info["observed"] * info["estimated"] > 0)
                rows.append(info)
            seen.append(key)
        assert len(seen) == 2 + 2 * len(STEPS)
        by_fold[name] = result
    return by_fold, pd.DataFrame(rows)


def context(bone, p):
    cohorts.DATA = bone
    ext, meta = cohorts.external_osteoclast()
    assert ext.index.equals(meta.index)
    high = meta["cell type"].eq("OC-like cells")
    assert high.any() and not high.all()
    rows = []
    for (method, g), a in p.groupby(["model", "gene"]):
        assert len(a) == 3
        present = g in ext.columns
        early = ext.loc[~high, g].mean() if present else np.nan
        late = ext.loc[high, g].mean() if present else np.nan
        pred = a.estimated.mean()
        rows.append(
            {
                "model": method,
                "gene": g,
                "covered": present,
                "early_n": int((~high).sum()),
                "late_n": int(high.sum()),
                "early": early,
                "late": late,
                "observed": late - early,
                "prediction": pred,
                "same_sign": (late - early) * pred > 0 if present else np.nan,
            }
        )
    return pd.DataFrame(rows)


def get_activity(folder, z):
    a = source(folder, "OC_activity.txt").set_index("Donor")
    names = [f"Donor{i}" for i in range(1, 9)]
    assert a.index.is_unique and set(a.index) == set(names)
    activity = a.loc[names]
    y = activity.Resorption.to_numpy(float)
    for f in z.values():
        f["TRAP"] = activity.TRAP_d9.to_numpy(float)
        assert all(np.isfinite(v).all() for v in f.values())
    assert np.isfinite(y).all() and (y > 0).all()
    return y


def assess(z, y, primary=PRIMARY, baselines=BASE):
    keys = ["mean", *z["fold0"].keys()]
    assert all(set(keys[1:]) == set(a) for a in z.values())
    perm = np.asarray(list(it.permutations(y)))
    use = np.arange(len(y))
    assert perm.shape == (40320, 8)
    base = mse(perm, linear_map(z, "mean"), use)
    rows = []
    for key in keys:
        op = linear_map(z, key)
        pred = op @ y
        e = mse(perm, op, use)
        delta = base - e
        omits = []
        for i in use:
            stay = use[use != i]
            rm = mse(y, linear_map(z, key, i), stay)
            ref = mse(y, linear_map(z, "mean", i), stay)
            omits.append(1 - rm / ref)
        np.testing.assert_allclose(np.mean((pred - y) ** 2), e[0])
        rows.append(
            {
                "method": key,
                "mse": e[0],
                "rmse": np.sqrt(e[0]),
                "mae": abs(pred - y).mean(),
                "gain": 1 - e[0] / base[0],
                "rho": spearmanr(pred, y).statistic,
                "p_gain": np.mean(delta >= delta[0] - 1e-11)
                if key != "mean"
                else np.nan,
                "omit_min": min(omits),
                "omit_max": max(omits),
                "omit_positive": sum(u > 0 for u in omits),
            }
        )
    r = pd.DataFrame(rows).set_index("method")
    # The training mean is the sole null rule. Include all other rules, even exact ties.
    r.loc[keys[1:], "holm"] = holm(r.loc[keys[1:], "p_gain"])
    original = pd.read_csv(WORK / "ffar4/prediction.csv", index_col="predictor")
    for k in ("mean", "markers", "TRAP"):
        np.testing.assert_allclose(
            r.loc[k, ["mse", "gain", "mae"]].values,
            original.loc[k, ["mse", "gain", "mae"]].values,
            atol=1e-8,
            rtol=1e-8,
        )
    main = r.loc[primary]
    decision = {
        "primary": primary,
        "positive_rho": main.rho > 0,
        "adjusted": main.holm < 0.05,
        "omissions": main.omit_min > 0,
        "margin": (main.mse <= 0.9 * r.loc[baselines, "mse"]).all(),
    }
    decision["passes"] = all(list(decision.values())[1:])
    return r.reset_index(), pd.DataFrame([decision])


def curves(z, y):
    rows = []
    for method in ("mean", *z["fold0"]):
        for size in range(2, 7):
            error = []
            worst_weight = 0.0
            below = above = 0
            clipped = []
            fits = 0
            for label, tr, te in groups():
                if len(tr) < size:
                    continue
                each = []
                capped = []
                for subset in it.combinations(tr, size):
                    train = np.array(subset)
                    op = (
                        ridge(z[label][method], train, te)
                        if method != "mean"
                        else np.full((len(te), size), 1 / size)
                    )
                    prediction = op @ y[train]
                    each.append((prediction - y[te]) ** 2)
                    worst_weight = max(worst_weight, np.abs(op).max())
                    below += int((prediction < 0).sum())
                    above += int((prediction > 100).sum())
                    capped.append(
                        (np.clip(prediction, y[train].min(), y[train].max()) - y[te])
                        ** 2
                    )
                    fits += 1
                error.extend(np.mean(each, axis=0))
                clipped.extend(np.mean(capped, axis=0))
            rows.append(
                {
                    "method": method,
                    "labels": size,
                    "held": len(error),
                    "fits": fits,
                    "rmse": np.sqrt(np.mean(error)),
                    "max_abs_weight": worst_weight,
                    "below_zero": below,
                    "above_100": above,
                    "clipped_rmse": np.sqrt(np.mean(clipped)),
                }
            )
    return pd.DataFrame(rows)


def main(bone, folder, write):
    z, internal = scores(bone, folder)
    external = context(bone, internal)
    y = get_activity(folder, z)
    table, decision = assess(z, y)
    learning = curves(z, y)
    for name, frame in {
        "internal": internal,
        "external": external,
        "erosion": table,
        "decision": decision,
        "learning": learning,
    }.items():
        text = frame.to_csv(index=False, float_format="%.12g")
        path = HERE / (name + ".csv")
        if write:
            path.write_text(text)
        assert text == path.read_text()
    print(decision.to_string(index=False))
    print(
        table.set_index("method").loc[[PRIMARY, *BASE]].round(4).to_string(index=True)
    )
    print(
        external.loc[external.model == "separate_3000"].round(4).to_string(index=False)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bone", type=Path)
    ap.add_argument("sources", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    main(args.bone, args.sources, args.write)
