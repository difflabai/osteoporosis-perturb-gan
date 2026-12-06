"""Compare the WHI absolute event frequencies and published time-to-event estimates."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    results = []
    with (ROOT / "setting_data.csv").open() as stream:
        for r in csv.DictReader(stream):
            active = 1000 * int(r["active_count"]) / int(r["active_n"])
            control = 1000 * int(r["control_count"]) / int(r["control_n"])
            results.append(
                {
                    "endpoint": r["endpoint"],
                    "active_per_1000": active,
                    "control_per_1000": control,
                    "difference_per_1000": active - control,
                    "published_hazard_ratio": r["hazard_ratio"],
                    "lower95_hr": r["lower95_hr"],
                    "upper95_hr": r["upper95_hr"],
                }
            )
    with (ROOT / "setting_effects.csv").open("w") as stream:
        w = csv.DictWriter(stream, fieldnames=results[0], lineterminator="\n")
        w.writeheader()
        w.writerows(results)


if __name__ == "__main__":
    main()
