"""Separate serious falls, fracture terms and low glucose, with a restricted comparator roster."""

import argparse
import gzip
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import additional_events as data
    import fall_risk_panel as panel
    from fall_risk_panel import HERE, P, publish, read, stamp
    from metabolic_events import DEATHS, TOTAL, get
require_local(panel, data)
PRIMARY = ["Fall", "Hip fracture", "Hypoglycaemia"]
OTHER = ["Fall", "Hypoglycaemia"]
FILES = ["counts.csv", "groups.csv", "sources.csv"]
LOCK = P / "events.json"


def store(cache, a):
    rows = {x.trial: x for x in a.itertuples()}
    if len(rows) != 15:
        raise ValueError("Different trial count")
    cache.mkdir(exist_ok=True, parents=True)
    version = get("version")
    if (cache / "version.json").exists() and json.loads(
        (cache / "version.json").read_bytes()
    ) != version:
        raise ValueError("Separate new registry snapshot")
    (cache / "version.json").write_text(json.dumps(version, sort_keys=True))
    ids = [k for k in sorted(rows) if not (cache / (k + ".json.gz")).exists()]
    for i in range(0, len(ids), 4):
        batch = ids[i : i + 4]
        args = {
            "filter.ids": ",".join(batch),
            "fields": "NCTId,LastUpdatePostDate,AdverseEventsModule",
            "pageSize": 10,
            "countTotal": "true",
            "format": "json",
        }
        batch_data = get("studies?" + urlencode(args))
        if (
            batch_data["totalCount"] != len(batch)
            or sorted(map(data.nct, batch_data["studies"])) != batch
        ):
            raise ValueError("Incomplete registry results")
        for t in batch_data["studies"]:
            k = data.nct(t)
            data.check_meta(t, rows[k])
            p = cache / (k + ".json.gz")
            tmp = p.with_suffix(".part")
            tmp.write_bytes(
                gzip.compress(
                    json.dumps(t, sort_keys=True, separators=(",", ":")).encode(),
                    mtime=0,
                )
            )
            tmp.replace(p)
        print("retrieved", batch, flush=True)
        time.sleep(1)
    if version != get("version"):
        raise ValueError("Registry changed during retrieval")


def find_terms(records):
    sites = set()
    for e in records.values():
        for item in e.get("seriousEvents", []):
            name = item["term"].strip().casefold()
            if "fracture" in name and name != "hip fracture":
                sites.add(name.capitalize())
    return PRIMARY + ["Severe Hypoglycemia", TOTAL, DEATHS] + sorted(sites)


def tables(panel_rows, items, sources):
    out = []
    groups = []
    for severity, terms in [("serious", find_terms(items)), ("other", OTHER)]:
        for r in panel_rows.itertuples():
            e = items[r.trial]
            if severity == "other":
                e = dict(e, seriousEvents=e.get("otherEvents", []))
            for term in terms:
                if (
                    r.trial == "NCT00701090"
                    and severity == "other"
                    and term == "Hypoglycaemia"
                ):
                    # Registry lists 519 and 518 at risk with 1,035 enrolled. Keep raw cells but withhold the contrast.
                    cells, _, present = data.entries(e, term)
                    if (
                        not present
                        or [data.cell(cells, k)[1] for k in ["EG000", "EG001"]]
                        != [519, 518]
                        or r.enrolled != 1035
                    ):
                        raise ValueError("Re-evaluate disputed denominators")
                    row, by = data.fractions(r, dict(e, seriousEvents=[]), term)
                    for q in by:
                        q["affected"], q["at_risk"] = data.cell(cells, q["arm"])
                    row.update(
                        status="incomplete",
                        notes="Other-event denominators exceed enrollment. No estimate.",
                    )
                else:
                    row, by = data.fractions(r, e, term)
                row["severity"] = severity
                out.append(row)
                if row["status"] != "absent":
                    groups.extend(dict(**a, severity=severity) for a in by)
    t = pd.DataFrame(out)
    if t.duplicated(["trial", "term", "severity"]).any():
        raise ValueError("Duplicate trial")
    for severity, expected in (("serious", find_terms(items)), ("other", OTHER)):
        ix = t[t.severity == severity]
        if set(ix.term) != set(expected) or len(ix) != len(panel_rows) * len(expected):
            raise ValueError("Incomplete trial grid")
    return t, pd.DataFrame(groups), pd.DataFrame(sources)


def collect(cache, t):
    items = {}
    out = []
    stamp_day = json.loads((cache / "version.json").read_bytes())["dataTimestamp"]
    for r in t.itertuples():
        raw = gzip.decompress((cache / (r.trial + ".json.gz")).read_bytes())
        e = data.check_meta(json.loads(raw), r)
        if str(e.get("frequencyThreshold", "")) != str(r.threshold):
            raise ValueError("Reporting threshold changed")
        items[r.trial] = e
        out.append(
            {
                "trial": r.trial,
                "updated": r.updated,
                "snapshot": stamp_day,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "threshold": r.threshold,
                "window": r.window,
            }
        )
    return tables(t, items, out)


def receipt():
    return {
        str(f.relative_to(HERE)): stamp(f)
        for f in [
            panel.LOCK,
            HERE / "additional_events.py",
            HERE / "fall_risk_events.py",
            *[P / n for n in FILES],
        ]
    }


def frozen():
    if json.loads(LOCK.read_bytes()) != receipt():
        raise ValueError("Role or extraction changed")
    return read(P / "counts.csv")


def run(cache, fetch, check):
    t = panel.frozen()[0]
    if fetch:
        store(cache, t)
    for n, y in zip(FILES, collect(cache, t), strict=True):
        publish(P / n, y, check)
    publish(LOCK, receipt(), check)
    out = frozen()
    a = out[out.term.isin(PRIMARY) & out.status.eq("complete")]
    print(a.groupby(["severity", "term", "series"]).size())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
