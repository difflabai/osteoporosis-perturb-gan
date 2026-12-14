"""Apply fixed contrasts to locked response vectors."""

import numpy as np
import pandas as pd

from infer import SEEDS, TISSUES
from prepare import HERE, MEASURED, PAIR, SHARED, save

SHARED_KEYS = ["genistein@" + u for u in SHARED]
MEASURED_KEYS = ["genistein@" + u for u in MEASURED]
MAIN = ["direct", "v17"]


def alignment(x, y):
    """Column-to-column cosines. A zero length vector contains no directional evidence."""

    def normalized(a):
        a = np.asarray(a, dtype=float)
        assert a.ndim == 2 and np.isfinite(a).all()
        norm = np.linalg.norm(a, axis=0)
        return a / np.where(norm > 1e-12, norm, 1)

    return normalized(x).T @ normalized(y)


def centered(x):
    return x - x.mean(axis=1, keepdims=True)


def recovery(samples):
    rows = []
    for tissue, profiles in samples.items():
        for p, by in profiles.items():
            assert set(by) == set(SEEDS)
            sets = {"shared": SHARED_KEYS}
            if tissue == "assay":
                sets["measured"] = MEASURED_KEYS
                sets["all"] = sorted(by[SEEDS[0]])
            else:
                sets["daidzein"] = ["daidzein@0.05", "daidzein@5"]
                sets["all"] = sorted(by[SEEDS[0]])
            for group, keys in sets.items():
                for held in SEEDS:
                    test = by[held][keys].values
                    others = np.mean(
                        [by[s][keys].values for s in SEEDS if s != held], axis=0
                    )
                    cos = alignment(centered(test), centered(others))
                    for j, key in enumerate(keys):
                        best = np.flatnonzero(cos[j] >= cos[j].max() - 1e-12)
                        rows.append(
                            {
                                "project": tissue,
                                "profile": p,
                                "group": group,
                                "seed": held,
                                "exposure": key,
                                "options": len(keys),
                                "closest": keys[best[0]] if len(best) == 1 else "tie",
                                "cosine": cos[j, j],
                                "best_other": np.delete(cos[j], j).max(),
                                "correct": len(best) == 1 and best[0] == j,
                            }
                        )
    return pd.DataFrame(rows)


def contrasts(sources):
    from contrast import alternative
    from inference import vectors

    out = {}
    for tissue in TISSUES:
        src = sources[tissue]
        path = src / "current_v17" if tissue == "osteoclast" else src
        other = alternative(path)
        result = {}
        for p in pd.read_csv(src / "profiles.csv.gz", nrows=0).columns[1:]:
            refs = {k: -v for k, v in vectors(tissue, src, p).items()}
            if tissue != "osteoclast":
                alt = other.loc[other[p + "-empirical"] != 0, [p + "-22", p + "-251"]]
            else:
                alt = other.filter(regex=r"-(22|251)$")
            assert refs["v17"].index.equals(alt.index)
            refs["separate"] = -alt.mean(axis=1)
            if tissue == "basal":
                folder = src.parent / "decline"
                refs["transcriptome"] = pd.read_csv(
                    folder / "mean_weights.csv", index_col="gene"
                ).tuned
                refs["top100"] = pd.read_csv(
                    folder / "selection.csv", index_col="gene"
                ).mean_weight
            result[p] = refs
        out[tissue] = result
    assert [len(out[k]) for k in TISSUES] == [3, 4, 2]
    return out


def score(frame, ref):
    ix = frame.index.intersection(ref.index)
    assert len(ix) > 1 and len(ix) == len(set(ix))
    return alignment(frame.loc[ix].values, ref.loc[ix].values[:, None]).ravel(), len(ix)


def aggregate(samples, refs):
    rows = []
    for tissue in TISSUES:
        profiles = samples[tissue]
        assert set(profiles) == set(refs[tissue])
        for p, by in profiles.items():
            keys = sorted(by[SEEDS[0]])
            subsets = [
                ("mean", SEEDS),
                *((f"seed_{s}", [s]) for s in SEEDS),
                *((f"omit_{s}", [t for t in SEEDS if t != s]) for s in SEEDS),
            ]
            for name, seeds in subsets:
                frame = sum(by[s][keys] for s in seeds) / len(seeds)
                assert len(frame.columns) == 8 and np.isfinite(frame.values).all()
                for rule, ref in refs[tissue][p].items():
                    cos, n = score(frame, ref)
                    rows.extend(
                        {
                            "project": tissue,
                            "profile": p,
                            "draw": name,
                            "exposure": key,
                            "rule": rule,
                            "genes": n,
                            "cosine": v,
                        }
                        for key, v in zip(keys, cos, strict=True)
                    )
    return pd.DataFrame(rows)


def checks(project, group, trial):
    table = group.pivot_table(
        index="exposure", columns="rule", values="cosine", aggfunc="mean"
    )
    assert np.isfinite(table.values).all() and len(table) == 8
    main = table[MAIN]
    a, b = [name + "@" + u for name, u in PAIR[project]]
    controls = (
        (main.loc[[a, b]].values > 0).all()
        if project == "osteoclast"
        else (main.loc[a] > main.loc[b]).all()
    )
    return {
        "project": project,
        "trial": trial,
        "controls": controls,
        "both_parent_levels": (
            main.loc[["genistein@0.01", "genistein@0.05"]].values > 0
        ).all(),
        "above_daidzein": (
            main.loc["genistein@0.05"] > main.loc["daidzein@0.05"]
        ).all(),
        "decline": bool(
            (table.loc["genistein@0.05", ["transcriptome", "top100"]] > 0).all()
        )
        if project == "basal"
        else None,
    }


def results(raw, repeat):
    summaries = []
    rows = []
    for tissue, d in raw.groupby("project"):
        full = d[d.draw == "mean"]
        rows.append(checks(tissue, full, "all"))
        for seed in SEEDS:
            rows.append(checks(tissue, d[d.draw == f"omit_{seed}"], f"omit_{seed}"))
        for p in sorted(d.profile.unique()):
            rows.append(checks(tissue, full[full.profile != p], f"omit_{p}"))
        g = (
            full.groupby(["project", "rule", "exposure"], as_index=False)
            .cosine.agg(["mean", "min", "max"])
            .reset_index()
        )
        g["rank"] = g.groupby("rule")["mean"].rank(ascending=False)
        summaries.append(g)
    sensitivity = pd.DataFrame(rows)
    decision = []
    for tissue, group in sensitivity.groupby("project"):
        z = repeat.loc[(repeat.project == tissue) & (repeat.group == "shared")]
        dose = z[z.exposure == "genistein@0.05"]
        assert (
            len(z) == len(dose) * 4
            and len(dose) == len(raw[raw.project == tissue].profile.unique()) * 3
        )
        cols = ["controls", "both_parent_levels", "above_daidzein"]
        if tissue == "basal":
            cols.append("decline")
        assert group[cols].notna().all().all()
        pass_all = group[cols].astype(bool).all()
        decision.append(
            {
                "project": tissue,
                "correct": int(z.correct.sum()),
                "n": len(z),
                "correct_50nM": int(dose.correct.sum()),
                "n_50nM": len(dose),
                "above_chance": z.correct.mean() > 0.25,
                "at_least_half": dose.correct.mean() >= 0.5,
                **pass_all.to_dict(),
                "tissue_criteria": bool(
                    z.correct.mean() > 0.25
                    and dose.correct.mean() >= 0.5
                    and pass_all.all()
                ),
            }
        )
    return pd.concat(summaries, ignore_index=True), sensitivity, pd.DataFrame(decision)


def evaluate(dest, samples, ranks, info, sources, write):
    """Commit the complete forecast and its rank metrics before opening the treated responses."""
    folder = str(dest.relative_to(HERE)) + "/"
    recovered = recovery(samples)
    by_profile = aggregate(samples, contrasts(sources))
    summary, sensitivity, decision = results(by_profile, recovered)
    avg = {}
    for label, by in [("decoded", samples["assay"]["ishikawa"]), ("rank", ranks)]:
        avg[label] = (sum(by.values()) / len(by)).add_prefix(label + "_")
    matrix = pd.concat(list(avg.values()), axis=1).rename_axis("gene").reset_index()
    assert matrix.shape[1] == 17 and not matrix.isna().any().any()
    for name, t in [
        ("draws.csv", info),
        ("recovery.csv", recovered),
        ("individual.csv", by_profile),
        ("ordering.csv", summary),
        ("sensitivity.csv", sensitivity),
        ("criteria.csv", decision),
        ("forecast.csv.gz", matrix),
    ]:
        save(folder + name, t, write)
    print(info.groupby("project")[["capped", "prefix"]].sum())
    print(decision.to_string(index=False))
    print(
        summary[(summary.rule.isin(MAIN)) & (summary.exposure == "genistein@0.05")]
        .round(5)
        .to_string(index=False)
    )
