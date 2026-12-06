"""Six-week and ten-week independent ambulation in the hip-fracture trial."""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "functional_response"))
from records import CONTROL, participants


def cohort():
    d = participants()
    return pd.DataFrame(
        dict(arm=d.arm, baseline=d.FAC_T0, current=d.FAC_T1, target=3.5, final=d.FAC_T2)
    )


def extra_endpoints(d, late):
    dependent = (d.baseline < 4).where(d.baseline.notna()).astype("boolean")
    early = (d.current >= 4).where(d.current.notna()).astype("boolean")
    # Denominator is the whole randomized arm for this joint trajectory.
    return {
        "dependent_then_independent_at_both_visits": dependent
        & early
        & late.astype("boolean")
    }
