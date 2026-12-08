"""Extract cluster-adjusted effects and arm summaries from the independent FinCH trial."""

import argparse
import re
from pathlib import Path

import pandas as pd
from cohort import csv_file, document
from lxml import etree


def extract(cache):
    root = etree.parse(str(document(cache, "finch.xml")))

    def table_rows(key):
        for tr in root.xpath(f'//table-wrap[@id="{key}"]//tr'):
            row = [" ".join("".join(c.itertext()).split()) for c in tr]
            yield [v for v in row if v]

    records = []

    def add(endpoint, period, n1, active, n0, usual, effect, adj, measure):
        nums = re.findall(r"-?\d+\.?\d*", effect.replace("−", "-"))
        assert len(nums) == 3
        records.append(
            {
                "endpoint": endpoint,
                "days": period,
                "programme_n": int(n1),
                "programme_value": active,
                "usual_n": int(n0),
                "usual_value": usual,
                "measure": measure,
                "adjustment": adj,
                "estimate": float(nums[0]),
                "low95": float(nums[1]),
                "high95": float(nums[2]),
            }
        )

    for row in table_rows("tbl2"):
        if row[0].endswith("days"):
            period, n1, _, rate1, n0, _, rate0, mild, _, full, _ = row
            for adj, effect in [("stratification", mild), ("full", full)]:
                add(
                    "falls_per_1000_resident_days",
                    period,
                    n1,
                    rate1,
                    n0,
                    rate0,
                    effect,
                    adj,
                    "incidence_rate_ratio",
                )
    for key in ["tbl3", "tbl4"]:
        endpoint = None
        for row in table_rows(key):
            if len(row) == 1:
                endpoint = row[0].rstrip(":")
            elif endpoint and re.fullmatch(r"\d+(?:-\d+)?", row[0]):
                day, n1, val1, n0, val0, mild, _, full, _ = row
                measure = "mean_difference" if key == "tbl3" else "odds_ratio"
                add(endpoint, day, n1, val1, n0, val0, mild, "stratification", measure)
                if full not in ["–", "—", "-"]:
                    add(endpoint, day, n1, val1, n0, val0, full, "full", measure)
    return pd.DataFrame(records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(extract(a.cache), "randomized_trial.csv", a.write)
