"""Compare participants with each serious event in two named randomized studies."""

import argparse
import gzip
import hashlib
import json
import time
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from scipy.stats import hypergeom
from scipy.stats.contingency import odds_ratio

from iteration_scope import local_imports, require_local

with local_imports():
    import pressure_rank as rank
    from pressure_rank import AML, HCT, HERE, IDS, MAIN, PRIOR, ROUND, P, publish, stamp

require_local(rank)
PRIMARY = "NCT00170950"
SHORT = "NCT00649389"
API = "https://clinicaltrials.gov/api/v2/studies/"
STUDIES = {
    PRIMARY: (
        "2023-10-24",
        "Double-blind period",
        "Benazepril / HCTZ",
        "Benazepril / Amlodipine",
    ),
    SHORT: ("2019-01-09", "12 weeks", "OM40/HCTZ25", "OM40/AML10"),
}
HIP = "Hip fracture"
SECOND = ["Fall", "Hypotension", "Hypokalaemia", "Hyponatraemia", "Oedema peripheral"]
BOTH = [HIP, "Femoral neck fracture"]
ALL = BOTH + ["Pelvic fracture"]
TOTAL = "Any serious event"
DEATHS = "Deaths"
EXTRA = {TOTAL: "serious", DEATHS: "deaths"}
FILES = ["trials.csv", "terms.csv", "unions.csv", "checked.csv", "interpretation.json"]
LOCK = P / "trials.json"


def get(cache, nct, fetch):
    path = cache / (nct + ".json.gz")
    if fetch and not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        link = API + nct + "?fields=NCTId,LastUpdatePostDate,AdverseEventsModule"
        for j in range(5):
            try:
                with urlopen(link, timeout=85) as f:
                    record = json.load(f)
                verify(record, nct)
                break
            except OSError:
                if j == 4:
                    raise
                time.sleep(2**j)
        blob = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
        tmp = path.with_suffix(".part")
        tmp.write_bytes(gzip.compress(blob, mtime=0))
        tmp.replace(path)
    b = gzip.decompress(path.read_bytes())
    return verify(json.loads(b), nct), hashlib.sha256(b).hexdigest()


def verify(record, nct):
    p = record["protocolSection"]
    e = record["resultsSection"]["adverseEventsModule"]
    groups = {v["id"]: v for v in e["eventGroups"]}
    meta = (
        p["statusModule"]["lastUpdatePostDateStruct"]["date"],
        e["timeFrame"],
        groups["EG001"]["title"],
        groups["EG000"]["title"],
    )
    if (
        nct != p["identificationModule"]["nctId"]
        or meta != STUDIES[nct]
        or len(groups) != len(e["eventGroups"])
    ):
        raise ValueError("Wrong trial, version, period or arms")
    return e


def records(e, nct):
    ids = ["EG001", "EG000"]
    groups = {v["id"]: v for v in e["eventGroups"]}
    serious = e["seriousEvents"]
    terms = [HIP]
    if nct == PRIMARY:
        fractures = {t["term"] for t in serious if "fractur" in t["term"].casefold()}
        terms += sorted(fractures - {HIP}) + SECOND + list(EXTRA)
    out = []
    for name in terms:
        if name in EXTRA:
            prefix = EXTRA[name]
            values = [
                groups[g].get(prefix + "Num" + field)
                for g in ids
                for field in ["Affected", "AtRisk"]
            ]
            organ = assessment = ""
        else:
            options = [t for t in serious if t["term"].casefold() == name.casefold()]
            if len(options) > 1:
                raise ValueError("Ambiguous event")
            t = options[0] if options else {}
            stats = t.get("stats", [])
            lookup = {r["groupId"]: r for r in stats}
            if len(stats) != len(lookup) or set(lookup) - set(groups):
                raise ValueError("Unknown or duplicate arm")
            values = [
                lookup.get(g, {}).get(k)
                for g in ids
                for k in ["numAffected", "numAtRisk"]
            ]
            organ = t.get("organSystem", "")
            assessment = t.get("assessmentType", "")
        if any(x is not None and (type(x) is not int or x < 0) for x in values):
            raise ValueError("Invalid counts")
        a, n, b, m = values
        if (a is not None and n is not None and a > n) or (
            b is not None and m is not None and b > m
        ):
            raise ValueError("Impossible counts")
        info = exact(a, n, b, m)
        out.append(
            dict(
                trial=nct,
                term=name,
                organ=organ,
                assessment=assessment,
                hctz=a,
                n_hctz=n,
                amlodipine=b,
                n_amlodipine=m,
                **info,
            )
        )
    return pd.DataFrame(out)


def exact(a, n, b, m):
    if any(x is None for x in (a, n, b, m)) or min(n, m) == 0:
        return {"status": "missing"}
    if not 0 <= a <= n or not 0 <= b <= m:
        raise ValueError("Invalid counts")
    r = {"per1000": 1000 * (a / n - b / m)}
    if a + b in (0, n + m):
        return dict(**r, status="uninformative")
    q = odds_ratio([[a, n - a], [b, m - b]], kind="conditional")
    low, high = q.confidence_interval()
    law = hypergeom(n + m, a + b, n)
    p = min(1.0, 2 * min(law.cdf(a), law.sf(a - 1)))
    return dict(**r, status="informative", odds=q.statistic, low=low, high=high, p=p)


def holm(v):
    p = np.array(v, dtype=float)
    if not np.isfinite(p).all() or (p < 0).any() or (p > 1).any():
        raise ValueError("Invalid probabilities")
    ix = np.argsort(p)
    values = np.empty(len(p))
    values[ix] = np.minimum(1, np.maximum.accumulate(p[ix] * np.arange(len(p), 0, -1)))
    return values


def overlap(q, terms):
    names = " + ".join(terms)
    x = q.set_index("term", verify_integrity=True).reindex(terms)
    ans = {"terms": names}
    for arm in ["hctz", "amlodipine"]:
        n = x["n_" + arm]
        counts = x[arm]
        if (
            not n.notna().all()
            or not counts.notna().all()
            or n.nunique() != 1
            or n.iloc[0] <= 0
        ):
            return {"terms": names, "status": "incompatible"}
        ans["n_" + arm] = int(n.iloc[0])
        ans["min_" + arm] = int(counts.max())
        ans["max_" + arm] = min(int(counts.sum()), int(n.iloc[0]))
    low = ans["min_hctz"] / ans["n_hctz"] - ans["max_amlodipine"] / ans["n_amlodipine"]
    high = ans["max_hctz"] / ans["n_hctz"] - ans["min_amlodipine"] / ans["n_amlodipine"]
    return dict(
        **ans, status="bounded", low_per1000=1000 * low, high_per1000=1000 * high
    )


def outcome(primary):
    if primary.status != "informative" or primary.low <= 1 <= primary.high:
        return {HCT: "unknown", AML: "unknown"}
    if primary.high < 1:
        return {HCT: "pass", AML: "fail"}
    if primary.low > 1:
        return {HCT: "fail", AML: "pass"}
    raise ValueError("Invalid confidence limits")


def assess(v, calls):
    pick = calls[calls["first"].eq(HCT) & calls.second.eq(AML)].copy()
    main = v[v.trial.eq(PRIMARY)]
    (hip,) = main[main.term.eq(HIP)].itertuples()
    grades = outcome(hip)
    pick["outcome"] = pick.choice.map(grades)
    if pick.outcome.isna().any() or not pick.method.is_unique:
        raise ValueError("Missing treatment")
    choices = pick.set_index("method")
    summary = {
        k: {
            "choice": choices.choice[k],
            "grade": choices.outcome[k],
            "tie": bool(choices.tie[k]),
        }
        for k in [MAIN, PRIOR]
    }
    answers = pd.DataFrame(
        [{"id": k, "outcome": grades[d]} for k, d in IDS.items() if d in grades]
    )
    return pd.DataFrame([overlap(main, t) for t in (BOTH, ALL)]), pick, answers, summary


def receipt():
    paths = [
        rank.LOCK,
        HERE / "pressure_trial.py",
        *[P / f for f in FILES],
        ROUND / "outcomes.csv",
    ]
    return {str(p.relative_to(HERE.parents[1])): stamp(p) for p in paths}


def frozen():
    rank.frozen()
    if json.loads(LOCK.read_text()) != receipt():
        raise ValueError("Changed trial results")
    return [pd.read_csv(P / f, float_precision="round_trip") for f in FILES[:-1]]


def run(cache, fetch, check):
    _, calls = rank.frozen()
    inputs = []
    parts = []
    for k, (date, period, a, b) in STUDIES.items():
        e, digest = get(cache, k, fetch)
        inputs.append(
            {
                "trial": k,
                "url": API + k + "?fields=NCTId,LastUpdatePostDate,AdverseEventsModule",
                "updated": date,
                "period": period,
                "EG001": a,
                "EG000": b,
                "sha256": digest,
            }
        )
        parts.append(records(e, k))
    v = pd.concat(parts, ignore_index=True)
    flags = v.trial.eq(PRIMARY) & ~v.term.isin(EXTRA)
    v.loc[flags, "holm"] = holm(v.loc[flags, "p"].fillna(1))
    bounds, checked, answers, summary = assess(v, calls)
    for f, t in zip(
        FILES, [pd.DataFrame(inputs), v, bounds, checked, summary], strict=True
    ):
        publish(P / f, t, check)
    publish(ROUND / "outcomes.csv", answers, check)
    publish(LOCK, receipt(), check)
    print(v[v.term.isin([HIP, *EXTRA])].to_string(index=False))
    print(bounds.to_string(index=False))
    print(summary)
    frozen()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
