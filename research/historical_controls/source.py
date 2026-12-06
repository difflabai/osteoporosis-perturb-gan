import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "participant_outcomes"))
sys.path.insert(0, str(ROOT.parent / "baseline_prognosis"))
from trial import participants


def pairs():
    df = participants()
    return df.loc[df.arm.eq("control"), ["key", "before", "after"]]
