"""Describe provoked pain at follow-up and limitations recorded during training."""

import pandas as pd
from prepare import ROOT, participants


def main():
    d = participants()
    training = d.loc[d.arm.eq(1)].dropna(subset=["last_rest", "last_training"])
    sessions = []
    for pain, group in training.groupby(training.last_rest.gt(0)):
        sessions.append(
            {
                "last_session_rest_pain": pain,
                "participants": len(group),
                "moderate_or_worse_during_training": group.last_training.ge(2).sum(),
            }
        )
    pd.DataFrame(sessions).to_csv(ROOT / "sessions.csv", index=False)
    arms, cells = [], []
    for arm, g in d.groupby("arm"):
        pair = g.dropna(subset=["outcome", "followup_companion"])
        ap = g.dropna(subset=["baseline", "outcome"])
        arms.append(
            {
                "arm": arm,
                "assigned": len(g),
                "paired_test_pain": len(ap),
                "mean_pain_change": (ap.outcome - ap.baseline).mean(),
                "test_pain_measured": g.outcome.count(),
                "moderate_test_pain": g.outcome.ge(2).sum(),
                "both_measured": len(pair),
                "nonblank_pain_limitation_field": g.pain_limited.count(),
                "training_limited_by_pain": g.pain_limited.eq(1).sum(),
                "session_count_known": g.sessions.count(),
                "median_completed_sessions": g.sessions.median()
                if g.sessions.count()
                else None,
            }
        )
        for rest_pain, h in pair.groupby(pair.followup_companion.gt(0)):
            painful = h[h.outcome.ge(2)]
            cells.append(
                {
                    "arm": arm,
                    "rest_pain_present": rest_pain,
                    "people": len(h),
                    "moderate_or_worse_test_pain": len(painful),
                    "independent_during_admission_with_test_pain": painful.independent.eq(
                        1
                    ).sum(),
                }
            )
    pd.DataFrame(arms).to_csv(ROOT / "arms.csv", index=False, float_format="%.8f")
    pd.DataFrame(cells).to_csv(ROOT / "linked.csv", index=False)


if __name__ == "__main__":
    main()
