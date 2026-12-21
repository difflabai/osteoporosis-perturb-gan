"""Compare the frozen bone formation profiles with nine sample series in GSE226565."""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_eval as ev
    from formation_eval import HERE, MAIN, TARGETS, P, pred, publish, read, stamp
require_local(ev, pred)
SERIES = "GSE226565"
META = SERIES + ".samples.txt"
RNA = SERIES + "_raw_counts.tsv.gz"
RAW = "e55d43357d0f8a55953e2240adc667e4d8771dffcd32cecea235b16469fe61e9"
PLAN = "811ce3c5646e9aa545e210fd099885c1462604e2"
OUT = P / "timecourse"
FILES = ["series.csv", "profiles.csv", "targets.csv", "summary.csv", "directions.csv"]


def samples(path):
    series = []
    for part in path.read_text().split("^SAMPLE = ")[1:]:
        lines = part.splitlines()

        def values(key, lines=lines):
            marker = "!Sample_" + key + " = "
            return [l[len(marker) :] for l in lines if l.startswith(marker)]

        (title,) = values("title")
        name, day = re.fullmatch(
            r"(OB[0-9A-Z]+_[A-Z]+_2D), Day ([0-9]+)", title
        ).groups()
        (label,) = values("description")
        (platform,) = values("platform_id")
        v = dict(z.split(": ", 1) for z in values("characteristics_ch1"))
        if v["time"] != "Day " + day or v["cell type"] != "Osteoprogenitor cells":
            raise ValueError("Unexpected specimen")
        series.append(
            {
                "sample": lines[0],
                "specimen": name,
                "day": int(day),
                "batch": v["batch"],
                "source": v["type"],
                "platform": platform,
                "label": label,
                "older_pair": v["age patient"] == "95",
            }
        )
    q = pd.DataFrame(series).sort_values(["specimen", "day"], ignore_index=True)
    if (
        len(q) != 47
        or q.specimen.nunique() != 14
        or not q.label.is_unique
        or not q["sample"].is_unique
        or q.duplicated(["specimen", "day"]).any()
    ):
        raise ValueError("Metadata alignment")
    for _, tab in q.groupby("specimen"):
        if (
            tab.source.nunique() != 1
            or tab.older_pair.nunique() != 1
            or tab.day.tolist() not in ([0], [0, 7, 14, 21], [0, 7, 14, 21, 28])
        ):
            raise ValueError("Changed series")
    q["included"] = q.groupby("specimen").day.transform("max") >= 21
    q["same_batch"] = q.groupby("specimen").batch.transform("nunique").eq(1)
    k = q[q.included & q.day.eq(0)]
    if (
        len(k) != 9
        or k.older_pair.sum() != 2
        or k.same_batch.sum() != 6
        or k.source.value_counts().to_dict()
        != {"Healthy": 3, "Callus": 3, "Nonunion": 3}
    ):
        raise ValueError("Unexpected series")
    return q


def counts(path, q):
    if stamp(path) != RAW:
        raise ValueError("Changed public counts")
    a = pd.read_csv(
        path, sep="\t", index_col=0, keep_default_na=False, float_precision="round_trip"
    )
    if a.shape != (29744, 47) or not a.index.is_unique or set(a) != set(q.label):
        raise ValueError("Count dictionary")
    if a.lt(0).any().any() or not np.isfinite(a).all().all() or a.sum().le(0).any():
        raise ValueError("Invalid counts")
    return np.log2(1 + 1e6 * a / a.sum())


def align(a, g):
    names = read(P / "profile_map.csv.gz")
    if not np.array_equal(names.target.to_numpy(), g):
        raise ValueError("Input order")
    used = (
        names.gene.isin(a.index)
        & names.gene.ne("")
        & ~names.gene.duplicated(keep=False)
    )
    ids = np.flatnonzero(used)
    cols = names.gene.iloc[ids].to_list()
    if len(cols) < 10000:
        raise ValueError("Insufficient overlap")
    return ids, cols


def measure(series, a):
    h, g = pred.frozen()
    ids, genes = align(a, g)
    rows = []
    target = []
    q = series[series.included]
    for n in (16, "null"):
        profiles = pred.average(h, n)
        for _, tab in q.groupby("specimen", sort=True):
            b = tab[tab.day.eq(0)].label.item()
            for v in tab[tab.day.gt(0)].itertuples():
                observed = a[v.label] - a[b]
                y = observed.loc[genes].to_numpy()
                for method, z in profiles.items():
                    sample = {
                        "arm": "original" if n == 16 else "swapped",
                        "method": method,
                        "specimen": v.specimen,
                        "source": v.source,
                        "same_batch": v.same_batch,
                        "older_pair": v.older_pair,
                        "day": v.day,
                    }
                    cosine, error_ratio, scale = ev.similarity(z[ids], y)
                    rows.append(
                        dict(
                            **sample,
                            shared=len(ids),
                            cosine=cosine,
                            error_ratio=error_ratio,
                            length_ratio=scale,
                        )
                    )
                    for gene in TARGETS:
                        x = float(z[ids[genes.index(gene)]]) if gene in genes else None
                        o = observed.get(gene, None)
                        sign = (
                            int(x * o > 0) if x is not None and o is not None else None
                        )
                        target.append(
                            dict(
                                **sample, gene=gene, predicted=x, observed=o, agree=sign
                            )
                        )
    return pd.DataFrame(rows), pd.DataFrame(target)


def subsets(t):
    yield "all", t
    yield "same_batch", t[t.same_batch]
    yield "drop_pair", t[~t.older_pair]
    yield from t.groupby("source")


def summarize(q, t):
    rows = []
    counts = []
    for (arm, day), tab in q.groupby(["arm", "day"]):
        for subset, x in subsets(tab):
            z = x.pivot(index="specimen", columns="method", values="cosine")
            both = (z.generated > z.direct) & (z.generated > z.projected)
            hard = x.pivot(index="specimen", columns="method", values="error_ratio")
            for method in pred.METHODS:
                gain = z.generated - z[method]
                rows.append(
                    {
                        "arm": arm,
                        "day": day,
                        "subset": subset,
                        "n": len(z),
                        "method": method,
                        "cosine": z[method].mean(),
                        "positive": int(z[method].gt(0).sum()),
                        "error_ratio": hard[method].mean(),
                        "beats_no_change": int(hard[method].lt(1).sum()),
                        "gain": gain.mean(),
                        "wins": int((gain > 0).sum()),
                        "ties": int((gain == 0).sum()),
                        "better_than_both": int(both.sum()),
                    }
                )
            y = t[t.arm.eq(arm) & t.day.eq(day) & t.specimen.isin(z.index)]
            for method, m in y.groupby("method"):
                values = m.pivot(index="specimen", columns="gene", values="observed")
                pair = values[["PTH1R", "FDPS"]].dropna().abs()
                for gene, v in m.groupby("gene"):
                    k = int(v.agree.count())
                    counts.append(
                        {
                            "arm": arm,
                            "day": day,
                            "subset": subset,
                            "n": len(z),
                            "method": method,
                            "gene": gene,
                            "available": k,
                            "mean": v.observed.mean(),
                            "up": int((v.observed > 0).sum())
                            if v.observed.count()
                            else None,
                            "down": int((v.observed < 0).sum())
                            if v.observed.count()
                            else None,
                            "matches": int(v.agree.sum()) if k else None,
                            "comparable": len(pair),
                            "pth_larger": int((pair.PTH1R > pair.FDPS).sum()),
                        }
                    )
    return pd.DataFrame(rows), pd.DataFrame(counts)


def decision(stats, directions):
    p = stats[(stats.arm == "original") & (stats.day == 21)]
    n = p[p.subset == "all"].set_index("method")
    q = p[(p.method == "generated") & (p.subset == "same_batch")].iloc[0]
    if n.n.to_list() != [9] * 3 or q.n != 6:
        raise ValueError("Denominators")
    edge = (
        (n.loc[["direct", "projected"], "gain"] > 0).all()
        and n.loc["generated", "better_than_both"] >= 8
        and q.better_than_both >= 5
    )

    def receptor(day):
        c = directions[
            (directions.arm == "original")
            & (directions.day == day)
            & directions.gene.eq("PTH1R")
            & directions.method.eq("generated")
        ].set_index("subset")
        return bool(
            c.at["all", "available"] == 9
            and c.at["all", "up"] >= 8
            and c.at["same_batch", "up"] >= 5
        )

    first = read(P / "metrics.csv")
    old = first[
        (first.study == "external")
        & (first.day == 14)
        & (first["size"].astype(str) == "16")
        & first.method.eq(MAIN)
    ]
    magnitude = n.loc["generated", "error_ratio"] < 1 and old.error_ratio.item() < 1
    return {
        "edge": bool(edge),
        "magnitude": bool(magnitude),
        "pth21": receptor(21),
        "pth7": receptor(7),
    }


def receipt():
    files = [
        HERE / "FORMATION_FOLLOWUP.md",
        HERE / "formation_followup.py",
        P / "decision.json",
        *[OUT / k for k in FILES],
    ]
    return {str(k.relative_to(HERE)): stamp(k) for k in files}


def run(root, check):
    s = samples(root / META)
    a = counts(root / RNA, s)
    q, t = measure(s, a)
    results, dirs = summarize(q, t)
    for name, val in zip(FILES, (s, q, t, results, dirs), strict=True):
        publish(OUT / name, val, check)
    verify = decision(results, dirs)
    publish(
        OUT / "decision.json",
        dict(
            plan=PLAN,
            **verify,
            inputs={META: stamp(root / META), RNA: RAW},
            archive=receipt(),
        ),
        check,
    )
    print(verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
