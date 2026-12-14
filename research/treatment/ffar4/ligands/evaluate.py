"""Score the precommitted FFAR4 choices and preserve unknown or conflicting results."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from rank import HERE, PAIRS, RULES, T1, T4, record, registered
from records import digest, source

LATER = "4ba20d2ab4b779ef4c2ce2f755dbc7f36aa82c06149d2c269f58f142a4c58516"
YES, NO, UNKNOWN = "pass", "fail", "unknown"


def classify(relation, nm, cutoff, low=True):
    if not np.isfinite(nm) or nm <= 0:
        return UNKNOWN
    if relation == "=":
        ok = nm <= cutoff if low else nm >= cutoff
    elif relation in ("<", "<="):
        if low and nm <= cutoff:
            return YES
        if not low and (nm < cutoff or (nm == cutoff and relation == "<")):
            return NO
        return UNKNOWN
    elif relation in (">", ">="):
        if not low and nm >= cutoff:
            return YES
        if low and (nm > cutoff or (nm == cutoff and relation == ">")):
            return NO
        return UNKNOWN
    else:
        return UNKNOWN
    return YES if ok else NO


def agree(values):
    s = set(values)
    return s.pop() if len(s) == 1 else UNKNOWN


def joint(a, b):
    if NO in (a, b):
        return NO
    if a == b == YES:
        return YES
    return UNKNOWN


def summarize(m, suffix):
    four = suffix == "4"
    assert len(m) and m.target.eq(T4 if four else T1).all()

    def status(th):
        return agree(classify(r.relation, r.nM, th, four) for r in m.itertuples())

    out = {
        "measured" + suffix: " | ".join(
            f"{r.relation}{r.nM:.10g}" for r in m.itertuples()
        ),
        "same_id" + suffix: m.id.nunique() == 1,
        "criterion" + suffix: status(300 if four else 3000),
        "log_exact" + suffix: np.median(np.log10(m.nM))
        if m.relation.eq("=").all() and m.nM.gt(0).all()
        else np.nan,
    }
    if four:
        out["strict"] = status(30)
    return out


def decisions(c, raw):
    rows = []
    for study, assays in PAIRS.items():
        matches = raw[raw.assay.isin(assays) & raw.eligible]
        for r in c[c.study.eq(study)].itertuples():
            result = {"study": study, "key": r.key, "cluster": r.cluster, "id": r.id}
            for suffix, assay in zip(["4", "1"], assays):
                m = matches[matches.key.eq(r.key) & matches.assay.eq(assay)]
                result.update(summarize(m, suffix))
            result["primary"] = (
                result["criterion4"]
                if len(assays) == 1
                else joint(result["criterion4"], result["criterion1"])
            )
            rows.append(result)
    return pd.DataFrame(rows)


def gains(block, rule):
    # Resample all observed components, with the same cluster weights for both
    # rankings. A draw can have more or fewer than five contributing selections.
    own = block.ridge_rank.le(5) & block.primary.eq(YES)
    rival = block[rule + "_rank"].le(5) & block.primary.ne(NO)
    delta = own.astype(int) - rival.astype(int)
    x = delta.groupby(block.cluster).sum().values
    low = high = np.nan
    if len(x) >= 2:
        changes = np.random.default_rng(90342).choice(x, (50000, len(x))).sum(axis=1)
        low, high = np.quantile(changes, [0.025, 0.975])
    return {
        "baseline": rule,
        "components": len(x),
        "confirmed_ridge": int(own.sum()),
        "possible_baseline": int(rival.sum()),
        "worst_gain": int(x.sum()),
        "lower": low,
        "upper": high,
        "gain_pass": bool(x.sum() >= 1 and low > 0),
    }


def rho(score, response):
    ok = response.notna()
    if score[ok].nunique() < 2 or response[ok].nunique() < 2:
        return np.nan
    return spearmanr(score[ok], response[ok]).statistic


def assess(forecast, decisions):
    merged = forecast.merge(decisions, on=["study", "key"], validate="m:1", how="left")
    assert not merged.primary.isna().any()
    hit, boost, corr = [], [], []
    for (study, fit), b in merged.groupby(["study", "fit"]):
        group = {"study": study, "fit": fit}
        for base in ("tug", "knn"):
            boost.append({**group, **gains(b, base)})
        for rule in ("pool", *RULES):
            slots = b if rule == "pool" else b[b[rule + "_rank"] <= 5]
            if rule != "pool":
                assert len(slots) == 5
            for endpoint in ("primary", "criterion4", "criterion1", "strict"):
                if study == "calcium" and endpoint == "criterion1":
                    continue
                if endpoint == "strict" and study != "calcium":
                    continue
                labels = slots[endpoint]
                assert labels.isin([YES, NO, UNKNOWN]).all()
                hit.append(
                    {
                        **group,
                        "rule": rule,
                        "endpoint": endpoint,
                        "slots": len(slots),
                        "hits": labels.eq(YES).sum(),
                        "misses": labels.eq(NO).sum(),
                        "unknown": labels.eq(UNKNOWN).sum(),
                        "components": slots.cluster.nunique(),
                    }
                )
            if rule == "pool":
                continue
            for s in ["4"] if study == "calcium" else ["4", "1"]:
                x = b["log_exact" + s]
                score = b.tug if rule == "tug" else -b[rule + s]
                corr.append(
                    {
                        **group,
                        "rule": rule,
                        "receptor": "FFAR" + s,
                        "equal_signs": x.notna().sum(),
                        "unique_levels": x.nunique(),
                        "spearman_vs_potency": rho(score, -x),
                    }
                )
    return pd.DataFrame(hit), pd.DataFrame(boost), pd.DataFrame(corr)


def patent(d):
    # US11261186B2 table gives A/B/C/D intervals. ChEMBL reports two midpoints
    # as exact. The C interval [200, 2000] nM overlaps the 300 nM threshold.
    raw = d[d.study.eq("calcium")].copy()
    grade = {"<200": "D", "=1100": "C", "=11000": "B", ">20000": "A"}
    raw["interval"] = raw.measured4.map(
        lambda s: agree(grade[k] for k in s.split(" | "))
    )
    assert raw.interval.isin(grade.values()).all()
    raw["primary"] = raw["criterion4"] = raw.interval.map(
        {"D": YES, "C": UNKNOWN, "B": NO, "A": NO}
    )
    raw["log_exact4"] = np.nan
    raw["same_id4"] = raw.same_id4.astype(bool)
    return raw


def main(folder, write):
    raw = source(folder, "test")
    before = source(folder, "train")
    assert (
        digest(raw) == LATER
        and digest(before) == pd.read_csv(HERE / "hashes.csv").through_2019.item()
    )
    later = registered(raw)
    all_data = pd.concat([later, registered(before)], ignore_index=True)
    refs = pd.read_csv(HERE / "references.csv")
    controls = (
        refs[["key", "name"]]
        .merge(all_data.drop(columns="smiles"), how="left", on="key")
        .sort_values(["name", "target", "year", "assay", "record"])
    )
    cs = pd.read_csv(HERE / "candidates.csv")
    outcomes = decisions(cs, later)
    assert len(outcomes) == len(cs) == 652 and outcomes.key.is_unique
    preds = pd.read_csv(HERE / "curve_predictions.csv.gz")
    full = preds[preds.fit.eq("full")]
    pd.testing.assert_frame_equal(
        full.reset_index(drop=True), pd.read_csv(HERE / "predictions.csv")
    )
    choices = pd.read_csv(HERE / "picks.csv")
    for rule in RULES:
        a = choices[choices.rule.eq(rule)].set_index(["study", "key"]).slot.sort_index()
        b = (
            full[full[rule + "_rank"] <= 5]
            .set_index(["study", "key"])[rule + "_rank"]
            .sort_index()
        )
        pd.testing.assert_series_equal(a, b, check_names=False)
    chosen = choices.merge(
        outcomes, on=["study", "key", "id", "cluster"], how="left", validate="m:1"
    )
    assert chosen.primary.notna().all()
    tests = later[later.assay.isin(sum(PAIRS.values(), ()))].drop(columns="smiles")
    hits, gains, assoc = assess(preds, outcomes)
    grouped = patent(outcomes)
    pat_hits, pat_gain, _ = assess(preds[preds.study.eq("calcium")], grouped)
    record(
        "patent_intervals",
        grouped[["key", "id", "interval", "primary", "strict"]],
        write,
    )
    record("patent_hits", pat_hits, write)
    record("patent_gains", pat_gain, write)
    for k, frame in [
        ("controls", controls),
        ("readings", tests),
        ("observed", outcomes),
        ("chosen", chosen),
        ("hits", hits),
        ("gains", gains),
        ("relations", assoc),
    ]:
        record(k, frame, write)
    print(
        hits[hits.fit.eq("full") & hits.endpoint.eq("primary")].to_string(index=False)
    )
    print(gains[gains.fit.eq("full")].to_string(index=False))
    print(
        outcomes[outcomes.study.ne("calcium") & outcomes.primary.eq(YES)].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.folder, args.write)
