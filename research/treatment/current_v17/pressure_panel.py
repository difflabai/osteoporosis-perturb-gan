"""Resolve five parent structures without using any outcome reports."""

import argparse
import sys

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import everyday_screen as s
    from context_data import publish
    from everyday_screen import HERE, stamp
require_local(s)
P = HERE / "pressure"
IDS = {
    "CHEMBL1055": "chlorthalidone",
    "CHEMBL1491": "amlodipine",
    "CHEMBL406": "indapamide",
    "CHEMBL1237": "lisinopril",
    "CHEMBL435": "hydrochlorothiazide",
}
PANEL = P / "panel.csv"
PLAN = HERE / "PRESSURE_PLAN.md"


def resolve():
    s.frozen()
    with local_imports():
        sys.path.insert(0, str(s.COMMON / "trial_effects"))
        import trial_rank as tr

        inv, _, _ = tr.inventory()
    parents = pd.DataFrame({"parent": list(IDS), "drug": list(IDS.values())})
    g = s.eligible_structures(parents, inv)
    print(g[["key", "name", "inchikey"]].to_string(index=False), flush=True)
    if len(g) != 5 or any(not r.name.startswith(IDS[r.key]) for r in g.itertuples()):
        raise ValueError("Changed names")
    return g


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    publish(PANEL, resolve(), args.check)
    print(stamp(PANEL), stamp(PLAN))
