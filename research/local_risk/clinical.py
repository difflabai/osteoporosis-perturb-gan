"""Bound randomized-arm fracture risks allowing every outcome in excluded participants."""

from calibrate import read, write, observed_effect


def main():
    source = read("fracture_counts.csv")
    rows = []
    for endpoint in dict.fromkeys(r["endpoint"] for r in source):
        arms = {
            r["arm"]: [int(r[k]) for k in ("events", "analyzed", "randomized")]
            for r in source
            if r["endpoint"] == endpoint
        }
        a, n, ra = arms["active"]
        c, m, rc = arms["control"]
        if ra != rc or not (0 <= a <= n <= ra and 0 <= c <= m <= rc):
            raise ValueError(
                "Expected valid event counts in two equally randomized arms"
            )
        missing_a, missing_c = ra - n, rc - m
        rows.append(
            dict(
                endpoint=endpoint,
                active_missing=missing_a,
                control_missing=missing_c,
                randomized_difference_min=a / ra - (c + missing_c) / rc,
                randomized_difference_max=(a + missing_a) / ra - c / rc,
                **observed_effect(a, n, c, m),
            )
        )
    write("clinical_bounds.csv", rows)


if __name__ == "__main__":
    main()
