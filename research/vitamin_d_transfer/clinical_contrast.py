"""Count fallers and episodes after a person's first recorded fall in the care trial."""

from pathlib import Path

import pandas as pd
from intervals import risk_difference

ROOT = Path(__file__).resolve().parent


def main():
    events = (
        pd.read_csv(ROOT / "observed_rates.csv")
        .set_index("study")
        .loc["Colorado long-term care"]
    )
    arms = pd.read_csv(ROOT / "fallers.csv").set_index("dose")
    a, b = arms.loc["high"], arms.loc["standard"]
    high, standard = int(events.active_events), int(events.control_events)
    rd, lo, hi = risk_difference(
        int(a.fallers), int(a.people), int(b.fallers), int(b.people)
    )
    result = {
        "high_fallers": a.fallers,
        "high_n": a.people,
        "standard_fallers": b.fallers,
        "standard_n": b.people,
        "high_recurrent_after_first": high - int(a.fallers),
        "standard_recurrent_after_first": standard - int(b.fallers),
        "fallers_crude_rd": rd,
        "lower95": lo,
        "upper95": hi,
    }
    pd.DataFrame([result]).to_csv(
        ROOT / "clinical_contrast.csv", index=False, float_format="%.10f"
    )


if __name__ == "__main__":
    main()
