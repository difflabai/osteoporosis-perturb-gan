"""Read fracture outcomes, drug treatment and follow-up denominators from source tables."""

import argparse
import re
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd
from statsmodels.stats.proportion import confint_proportions_2indep

from cohort import source, table


def rows(doc, table_id):
    section = doc.find(f".//table-wrap[@id='{table_id}']")
    return [
        [" ".join("".join(c.itertext()).split()) for c in row]
        for row in section.findall(".//tr")
    ]


def japanese(doc, write):
    service_n, usual_n = 83, 80
    prose = " ".join(" ".join(doc.itertext()).split())
    assert (
        "83 were allocated to the LI group" in prose
        and "80 to the non-LI group" in prose
    )
    out = []
    for visit, _, _, service, usual in rows(doc, "Tab4")[2:]:
        a, n = map(int, service.split()[0].split("/"))
        b, m = map(int, usual.split()[0].split("/"))
        lo, hi = confint_proportions_2indep(
            a, n, b, m, method="newcomb", compare="diff"
        )
        # Margins over all assigned people with unknown fracture status by the visit.
        lower = a / service_n - (b + usual_n - m) / usual_n
        upper = (a + service_n - n) / service_n - b / usual_n
        out.append((visit, a, n, b, m, a / n - b / m, lo, hi, lower, upper))
    table(
        pd.DataFrame(
            out,
            columns=[
                "visit",
                "service_fractures",
                "service_assessed",
                "usual_fractures",
                "usual_assessed",
                "available_difference",
                "ci_low",
                "ci_high",
                "randomized_bound_low",
                "randomized_bound_high",
            ],
        ),
        "japan_fractures.csv",
        write,
    )
    med_rows = rows(doc, "Tab2")
    n, m = (int(re.search(r"n = (\d+)", x)[1]) for x in med_rows[0][1:3])
    out = []
    for visit, service, usual, _ in med_rows[1:]:
        a, b = (int(re.match(r"\d+", cell)[0]) for cell in (service, usual))
        out.append((visit, a, n, b, m, a / n - b / m))
    table(
        pd.DataFrame(
            out,
            columns=[
                "visit",
                "service_drug",
                "service_n",
                "usual_drug",
                "usual_n",
                "difference",
            ],
        ),
        "japan_treatment.csv",
        write,
    )


def norwegian(doc, write):
    current = []
    entries = iter(rows(doc, "Tab4")[1:])
    for sex_row in entries:
        (sex,) = sex_row
        assert sex in ("Women", "Men")
        for _ in range(2):
            control, service = next(entries), next(entries)
            outcome, group = control[:2]
            assert group == "No FLS" and service[0] == "FLS"
            control_years, control_events = (
                int(x.replace(",", "")) for x in control[2:4]
            )
            years, events = (int(x.replace(",", "")) for x in service[1:3])
            hr, low, high = map(float, re.findall(r"\d+\.\d+", service[-2]))
            current.append(
                (
                    sex,
                    outcome,
                    years,
                    events,
                    control_years,
                    control_events,
                    1000 * events / years,
                    1000 * control_events / control_years,
                    hr,
                    low,
                    high,
                )
            )
    assert len(current) == 4
    table(
        pd.DataFrame(
            current,
            columns=[
                "sex",
                "outcome",
                "service_person_years",
                "service_events",
                "usual_person_years",
                "usual_events",
                "service_per_1000_py",
                "usual_per_1000_py",
                "adjusted_hr",
                "ci_low",
                "ci_high",
            ],
        ),
        "norway_outcomes.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    japanese(ElementTree.parse(source(a.cache, "japan.xml")).getroot(), a.write)
    norwegian(ElementTree.parse(source(a.cache, "norway.xml")).getroot(), a.write)
