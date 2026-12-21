"""Exact ingredient rules shared by the two independent surveys."""

import sys
from contextlib import contextmanager

from iteration_scope import local_imports, require_local

with local_imports():
    import pressure_rank as rank

require_local(rank)
DRUGS = [rank.CLT, rank.HCT, "indapamide", rank.LIS, rank.AML, "perindopril"]
OTHER = "metolazone chlorothiazide bendroflumethiazide polythiazide methyclothiazide trichlormethiazide quinethazone hydroflumethiazide"
BLOCK = set(DRUGS + OTHER.split())
COMPARATORS = [rank.AML, rank.LIS]
if not set(rank.IDS.values()) == set(DRUGS[:-1]):
    raise ValueError("Changed panel")


def count(n):
    return str(int(n)) if n >= 10 else "<10"


@contextmanager
def survey_imports(*dirs):
    # Training uses its own scripts/cohorts.py. Two survey directories both
    # call their helpers compare.py. Keep the three sets of sibling imports separate.
    modules = [
        "cohorts",
        "compare",
        "baseline",
        "followup",
        "effects",
        "files",
        "survey",
        "exams",
        "select_users",
    ]
    original = {k: sys.modules.pop(k) for k in modules if k in sys.modules}
    with local_imports():
        sys.path[:0] = [str(rank.HERE.parent / v) for v in dirs]
        try:
            yield
        finally:
            for k in modules:
                sys.modules.pop(k, None)
            sys.modules.update(original)
