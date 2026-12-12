"""Challenge one named osteoclast prediction with measured mouse directions."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from bars import HERE, MARKERS, save

WEAK = "CHEMBL2336735"
ACTIVE = "TPPU"
GENES = MARKERS + ["EPHX2"]
BASES = ("decrease", "direct", "empirical", "conditional", "separate")
LIMITS = (320, 8192)
PROFILES = ("day9", "oc_like")
SEEDS = (61, 127, 293)
SMALL = 1e-12


def collect(neuron, airway, write):
    shared = neuron / "research/treatment/ephx2"
    sys.path.insert(0, str(shared))
    from catalog import publish
    from common import controls, full_frames, mean_response, scores
    from inference import decoded, masked, project_inputs

    bone = HERE.parents[2]
    sources, manifest = project_inputs(airway, bone)
    publish("inputs", manifest, False)
    directions = full_frames(airway, bone)["osteoclast"]
    ref = controls(directions, "osteoclast", "day9")
    known = pd.read_csv(shared / "common_cosines.csv")
    known = known[(known.project == "osteoclast") & ~known.centered]
    panel = pd.read_csv(shared / "panel.csv").set_index("name")
    if not (
        panel.um.eq(0.1).all()
        and panel.loc[ACTIVE, "pair"] == panel.loc[WEAK, "pair"]
        and panel.loc[WEAK, "role"] == "weak"
    ):
        raise ValueError("Mismatch in molecule or nominal concentration")
    refs = ref.reindex(GENES).copy()
    refs.insert(0, "decrease", -1.0)
    save("baseline", refs.rename_axis("gene").reset_index(), write)
    rows = []
    support = []
    for cap, dest in zip(LIMITS, [shared, shared / "extended"], strict=True):
        whole, stats = decoded(dest, sources, masked(sources, cap))
        publish(("extended/" if cap == 8192 else "") + "draw_stats", stats, False)
        drug = whole["osteoclast"]
        for profile in PROFILES:
            runs = drug[profile]
            for omit in (0, *SEEDS):
                x = mean_response(runs, omit or None)
                meta = {"cap": cap, "profile": profile, "omit": omit}
                y, n = scores(x, ref)
                check = known.loc[
                    (known.cap == cap)
                    & (known.profile == profile)
                    & (known.omit == omit)
                ]
                if not (n == 17517 and set(panel.index) == set(x)):
                    raise ValueError("Incomplete projection")
                expected = check.pivot(index="name", columns="rule", values="cosine")
                np.testing.assert_allclose(
                    y, expected.loc[y.index, y.columns], atol=1e-9, rtol=1e-8
                )
                z = x.reindex(GENES)
                rows.append(z.rename_axis("gene").reset_index().assign(**meta))
                for name in z.columns:
                    support.append(
                        dict(
                            **meta,
                            name=name,
                            genes=int(z.loc[MARKERS, name].notna().sum()),
                            nonzero=int(z.loc[MARKERS, name].abs().gt(SMALL).sum()),
                            EPHX2=z.loc["EPHX2", name],
                        )
                    )
    save("responses", pd.concat(rows, ignore_index=True), write)
    save("coverage", pd.DataFrame(support), write)


def references(dose, df):
    d = df.loc[df.um.eq(dose)].set_index("measurement").loc[MARKERS]
    r = d.relative.to_numpy()
    for scale in ("fraction", "log2"):
        if scale == "fraction":
            yield scale, r - 1
        # Avoid treating line thickness at or touching the origin as nonzero.
        elif d.minimum.gt(0).all():
            yield scale, np.log2(r)


def compare(x, y):
    if len(y) != x.shape[0]:
        raise ValueError("Gene axis")
    norm = np.linalg.norm(x, axis=0) * np.linalg.norm(y)
    ok = np.isfinite(x).all(0) & np.isfinite(y).all() & (norm > SMALL)
    cos = np.full(x.shape[1], np.nan)
    cos[ok] = (x[:, ok].T @ y) / norm[ok]
    supplied = np.isfinite(x)
    exact = (np.abs(x) > SMALL) & supplied
    matches = ((x * y[:, None] > 0) & exact).sum(axis=0)
    return cos, matches, exact.sum(axis=0), supplied.sum(axis=0)


def sets(z, ref):
    active = [k for k in z if k not in ("cap", "profile", "omit", "gene")]
    for (cap, omit), part in z.groupby(["cap", "omit"]):
        profiles = {}
        for name in PROFILES:
            profiles[name] = (
                part.loc[part.profile.eq(name)]
                .set_index("gene", verify_integrity=True)
                .loc[MARKERS, active]
            )
        profiles["equal"] = (profiles["day9"] + profiles["oc_like"]) / 2
        for role, drugs in profiles.items():
            yield (
                {"cap": cap, "omit": omit, "profile": role},
                pd.concat([ref.loc[MARKERS, list(BASES)], drugs], axis=1),
            )


def analyze(z, ref, measure):
    results = []
    checks = []
    targets = [
        (dose, k, y) for dose in (0.1, 1.0, 10.0) for k, y in references(dose, measure)
    ]
    for meta, x in sets(z, ref):
        labels = list(x.columns)
        assert len(labels) == len(set(labels)) == 13
        j = labels.index(ACTIVE)
        k = labels.index(WEAK)
        for dose, scale, y in targets:
            for drop in ["none", *MARKERS] if dose == 0.1 else ["none"]:
                keep = np.array([m != drop for m in MARKERS])
                d = dict(
                    **meta, um=dose, scale=scale, without=drop, required=int(keep.sum())
                )
                c, a, m, g = compare(x.to_numpy()[keep], y[keep])
                if drop == "none":
                    for h, model in enumerate(labels):
                        results.append(
                            dict(
                                **d,
                                predictor=model,
                                common=g[h],
                                nonzero=m[h],
                                sign_hits=a[h],
                                cosine=c[h],
                            )
                        )
                best = np.max(c[: len(BASES)])
                delta = (
                    c[j] - max(best, c[k])
                    if np.isfinite([best, c[k]]).all()
                    else np.nan
                )
                checks.append(
                    dict(
                        **d,
                        TPPU=c[j],
                        weak=c[k],
                        best_baseline=best,
                        margin=delta,
                        hits=a[j],
                        zero=g[j] - m[j],
                        missing=keep.sum() - g[j],
                        beats=bool(delta > SMALL and c[j] > 0),
                        passes=bool(
                            delta > SMALL
                            and c[j] > 0
                            and a[j] >= keep.sum() - 2
                            and g[j] == keep.sum()
                        ),
                    )
                )
    return pd.DataFrame(results), pd.DataFrame(checks)


def main(args):
    if args.decode:
        collect(args.neuron, args.airway, args.write)

    def load(k):
        return pd.read_csv(HERE / (k + ".csv"))

    z = load("responses")
    ref = load("baseline").set_index("gene")
    t, checks = analyze(z, ref, load("effect"))
    if not (len(z) == 144 and len(set(z.gene)) == 9 and set(z.omit) == {0, *SEEDS}):
        raise ValueError("Missing batches")
    if not (len(t) == 1560 and len(checks) == 504):
        raise ValueError("Unexpected endpoints")
    save("alignment", t, args.write)
    save("decision", checks, args.write)
    print(
        checks.query("um==.1 and omit==0 and scale=='fraction' and without=='none'")
        .round(3)
        .to_string(index=False)
    )
    print(checks.query("um==.1").groupby(["cap", "scale"])[["beats", "passes"]].sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("neuron", type=Path)
    p.add_argument("airway", type=Path)
    p.add_argument("--decode", action="store_true")
    p.add_argument("--write", action="store_true")
    main(p.parse_args())
