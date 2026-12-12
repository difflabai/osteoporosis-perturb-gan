"""Replay fixed ordered CSV choices in the shared report format.

These are retrospective exports. The CSV files predate their corresponding
tests. Rebuilding a report creates no prospective evidence.
"""

import argparse
import csv
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path, **filters):
    with (HERE / path).open(newline="") as f:
        return [
            r for r in csv.DictReader(f) if all(r[k] == v for k, v in filters.items())
        ]


def result(v):
    return {
        "True": "pass",
        "False": "fail",
        "": "unknown",
        "hit": "pass",
        "miss": "fail",
        "unknown": "unknown",
    }[v]


def export(
    name,
    title,
    endpoint,
    comment,
    folder,
    commit,
    picks,
    scored,
    labels,
    identity,
    outcome,
    write=False,
    rule="rule",
    rank="rank",
):
    order = {name: [] for name in labels.values()}
    assert set(labels) == {r[rule] for r in picks}
    for r in sorted(picks, key=lambda r: int(r[rank])):
        values = order[labels[r[rule]]]
        assert int(r[rank]) == len(values) + 1
        key = identity(r)
        assert key and key not in values
        values.append(key)
    assert len({len(v) for v in order.values()}) == 1
    keys = {k for v in order.values() for k in v}
    outcomes = {}
    for r in scored:
        key = identity(r)
        if key in keys:
            v = outcome(r)
            assert v in {"pass", "fail", "unknown"} and outcomes.setdefault(key, v) == v
    assert outcomes.keys() == keys
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["id", "outcome"])
    writer.writerows(sorted(outcomes.items()))
    meta = {
        "title": title,
        "endpoint": endpoint,
        "design": f"{comment} Retrospective export of ordered choices committed at {commit} before scoring.",
        "source": f"research/treatment/{folder}/README.md",
    }
    path = HERE.parent / "rounds" / ("2026-12-12-" + name)
    for file, content in [
        ("picks.json", order),
        ("round.json", meta),
        ("outcomes.csv", buf.getvalue()),
    ]:
        text = (
            content
            if isinstance(content, str)
            else json.dumps(content, indent=2, ensure_ascii=False) + "\n"
        )
        target = path / file
        if write:
            path.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        else:
            assert target.read_text() == text, target
    print(
        name,
        [
            (
                sum(outcomes[k] == "pass" for k in v),
                sum(outcomes[k] == "unknown" for k in v),
            )
            for v in order.values()
        ],
    )


def replay(write):
    for split, title, endpoint in [
        (
            "dose",
            "GPR35 activity in a newer chemical series",
            "Agonist EC50 at or below 1 µM.",
        ),
        (
            "library",
            "GPR35 activity in a different library",
            "Response at least 50% of maximum.",
        ),
    ]:
        f = {"split": split, "far": "False", "selected": "True"}
        export(
            "gpr35-" + split,
            title,
            endpoint,
            "Full held panel. Receptor activation alone cannot establish reduced erosion.",
            "gpr35",
            "28a62ef",
            read("gpr35/picks.csv", **f),
            read("gpr35/results.csv", **f),
            {
                "neighbor": "Nearest positive",
                "ridge": "Chemical kernel ridge",
                "acids": "Acidity",
            },
            lambda r: r["key"],
            lambda r: result(r["endpoint"]),
            write,
        )
    folder = "ffar4/ligands"
    for study, display in [
        ("mass", "dynamic mass"),
        ("phosphate", "inositol phosphate"),
        ("calcium", "calcium"),
    ]:
        single = study == "calcium"
        endpoint = (
            "FFAR4 EC50 at or below 300 nM."
            if single
            else "FFAR4 EC50 at or below 300 nM and FFAR1 EC50 at least 3,000 nM."
        )
        comment = (
            "Source intervals restored after scoring. No FFAR1 selectivity test."
            if single
            else "Uninformative limits remain unresolved. This tests receptor activity."
        )
        export(
            "ffar4-" + study,
            "FFAR4 " + display + " response",
            endpoint,
            comment,
            folder,
            "ae27b99",
            read(folder + "/picks.csv", study=study),
            read(folder + "/patent_intervals.csv")
            if single
            else read(folder + "/chosen.csv", study=study),
            {
                "tug": "TUG-891 similarity",
                "knn": "Three neighbors",
                "ridge": "Chemical kernel ridge",
            },
            lambda r: r["key"],
            lambda r: r["primary"],
            write,
            rank="slot",
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    replay(p.parse_args().write)
