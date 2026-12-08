"""Check next-year fall counts against next year's history when both are released."""

import argparse
from pathlib import Path

from cohort import csv_file, residents
from score import read


def check(cache):
    held, _ = read(cache)
    history = residents(cache)
    nxt = history[["PERSON_ID", "YEAR_T", "FALL_COUNT_T"]].copy()
    nxt["YEAR_T"] -= 1
    nxt = nxt.rename(columns={"FALL_COUNT_T": "following_predictor_count"})
    pairs = held.reset_index().merge(
        nxt, on=["PERSON_ID", "YEAR_T"], how="left", validate="one_to_one"
    )
    pairs["next_history_available"] = pairs.following_predictor_count.notna()
    pairs["fallers"] = pairs.FALL_COUNT_NEXT_YEAR > 0
    pairs["disagreements"] = pairs.next_history_available & (
        pairs.following_predictor_count != pairs.FALL_COUNT_NEXT_YEAR
    )
    return (
        pairs.groupby("next_history_available")
        .agg(
            resident_years=("PERSON_ID", "size"),
            distinct_residents=("PERSON_ID", "nunique"),
            falls=("FALL_COUNT_NEXT_YEAR", "sum"),
            fallers=("fallers", "sum"),
            overlapping_count_disagreements=("disagreements", "sum"),
        )
        .reset_index()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(check(a.cache), "outcome_audit.csv", a.write)
