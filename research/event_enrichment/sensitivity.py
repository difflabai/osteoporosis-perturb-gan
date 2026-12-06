"""Bound D-Health's unlinked fractures and test the frozen rule in daily-dose VITAL."""

import numpy as np
import pandas as pd
from evaluate import ARMS, ROOT, contrast, inv_odds, losses, odds, save


def main():
    trials = pd.read_csv(ROOT / "additional.csv").set_index(["study", "arm"])
    if not trials.index.is_unique:
        raise ValueError("Duplicate trial arm")
    summary = []
    for trial in ["D-Health", "VITAL"]:
        data = trials.loc[trial].loc[list(ARMS)]
        y, n, total = data[["events", "analyzed", "randomized"]].to_numpy().T
        if (y > n).any() or (n > total).any() or (y < 0).any():
            raise ValueError("Invalid patient counts")
        contrast(summary, y, n, trial)
        low = y / total
        high = (y + total - n) / total
        summary[-1].update(missing_min=low[0] - high[1], missing_max=high[0] - low[1])
    save("additional_effects", summary)
    evaluation = trials.loc["VITAL"].loc[list(ARMS)]
    risk = (evaluation.events / evaluation.analyzed).to_numpy()
    active, control = risk
    c = (evaluation.loc["control", "events"] + 0.5) / (
        evaluation.loc["control", "analyzed"] + 1
    )
    comparisons = []
    for row in pd.read_csv(ROOT / "frozen.csv").itertuples():
        p = np.array([row.active, row.control])
        pos, neg = losses(p)
        anchored = inv_odds(odds(c) * row.odds_ratio)
        comparisons.append(
            {
                "method": row.method,
                "difference_error_pp": 100 * abs(row.difference - active + control),
                "log_loss": np.mean(risk * pos + (1 - risk) * neg),
                "anchored_active": anchored,
                "anchored_error_pp": 100 * abs(anchored - active),
            }
        )
    save("daily_scores", comparisons)


if __name__ == "__main__":
    main()
