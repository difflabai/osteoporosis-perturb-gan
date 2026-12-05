"""Diagnose baseline-risk shift using the later trial’s observed placebo risk."""

from score import external_risk, read_rows, write_rows

if __name__ == "__main__":
    rates = {}
    source = read_rows("development.csv")
    for arm in ("active", "comparator"):
        rows = [r for r in source if r["arm"] == arm]
        rates[arm] = sum(int(r["events"]) for r in rows) / sum(
            int(r["total"]) for r in rows
        )
    ratio = rates["active"] / rates["comparator"]
    evaluation = {
        (r["subgroup"], r["arm"]): external_risk(r) for r in read_rows("evaluation.csv")
    }
    output = []
    for group in sorted({k[0] for k in evaluation}):
        control = evaluation[group, "comparator"]
        observed = evaluation[group, "active"]
        output.append(
            {
                "subgroup": group,
                "earlier_overall_risk_ratio": f"{ratio:.5f}",
                "observed_later_placebo_pct": f"{100 * control:.5f}",
                "estimated_later_active_pct": f"{100 * control * ratio:.5f}",
                "observed_later_active_pct": f"{100 * observed:.5f}",
                "estimated_difference_pp": f"{100 * control * (ratio - 1):.5f}",
                "observed_difference_pp": f"{100 * (observed - control):.5f}",
            }
        )
    write_rows("baseline_risk.csv", output)
