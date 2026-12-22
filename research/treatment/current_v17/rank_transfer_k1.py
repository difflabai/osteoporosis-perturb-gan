"""Translate event totals to bounds on observed participants. Never infer independence."""

import argparse
import itertools

from iteration_scope import local_imports, require_local

with local_imports():
    import completion_data
    import transfer_inputs as src
require_local(src, completion_data)
OUT = src.OUTPUT
URL = "https://link.springer.com/article/10.1007/s11657-023-01288-w"
PAPER = "https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0050196#pmed-0050196-g004"


def allocations(totals, participants, assigned):
    """All ways participants could account for the observed event counts."""
    if (
        len(totals) != len(assigned)
        or any(x < 0 for x in totals)
        or any(n <= 0 for n in assigned)
    ):
        raise ValueError("Check counts")
    ranges = [
        range(int(v > 0), min(n, v) + 1) for v, n in zip(totals, assigned, strict=True)
    ]
    rows = [a for a in itertools.product(*ranges) if sum(a) == participants]
    if not rows:
        raise ValueError("Impossible event total")
    return rows


FLOW = "https://link.springer.com/content/pdf/10.1007/s11657-023-01288-w.pdf#page=7"


def followup(data):
    """A stress test after reading the ranked lists. An event may precede withdrawal."""
    rows = []
    for item in data:
        size = item["n_per_arm"]
        a, b = item["observed_k1"], item["observed_placebo"]
        if size != 35 or not 0 < a <= size - 3 or not 0 < b <= size - 5:
            raise ValueError("Check published arms")
        # The trial does not give individual follow-up histories. Bound only
        # additional first cases among those who left. No reassignment of events.
        for i, j in itertools.product(range(4), range(6)):
            rows.append(
                {
                    "scenario": item["scenario"],
                    "observed_k1": a,
                    "observed_placebo": b,
                    "n_per_arm": size,
                    "left_k1": 3,
                    "left_placebo": 5,
                    "left_mk4": 4,
                    "extra_k1": i,
                    "extra_placebo": j,
                    "fewer_per_100": 100 * (b + j - a - i) / size,
                    "source": FLOW,
                }
            )
    return rows


def counts(check):
    # Trial NCT01232647. Table 1 gives equal randomized sizes.
    # The adverse events paragraph gives fractures by arm and people overall.
    arms = (35, 35, 35)
    observed = (4, 6, 2)
    choices = allocations(observed, 11, arms)
    data = []
    for i, (treated, placebo, mk4) in enumerate(choices, 1):
        if sum(observed) != 12:
            raise ValueError("Check the source")
        estimate, low, high = completion_data.interval(
            placebo, treated, arms[1], arms[0]
        )
        data.append(
            {
                "trial": "NCT01232647",
                "scenario": i,
                "k1_events": observed[0],
                "placebo_events": observed[1],
                "mk4_events": observed[2],
                "people_total": 11,
                "n_per_arm": 35,
                "observed_k1": treated,
                "observed_placebo": placebo,
                "observed_mk4": mk4,
                "fewer_per_100": estimate,
                "conditional_low": low,
                "conditional_high": high,
                "source": URL,
            }
        )
    src.save(OUT / "k1_bounds.csv", data, check)
    # Trial NCT00150969. Keep the difference between events and first fractures visible.
    trial = next(
        r
        for r in src.read(src.HERE / "everyday/results.csv")
        if r["trial"] == "NCT00150969"
    )
    if (
        trial["unit"],
        trial["active_n"],
        trial["control_n"],
        trial["active_value"],
        trial["control_value"],
        trial["outcome"],
    ) != ("events", "217", "223", "11", "21", "unknown"):
        raise ValueError("Check ECKO event counts")
    categories = [
        {
            "category": t,
            "k1_events": e1,
            "k1_people": p1,
            "control_events": e0,
            "control_people": p0,
            "source": PAPER,
        }
        for t, e1, p1, e0, p0 in [
            ("clinical", 11, 9, 21, 20),
            ("fragility", 6, 4, 11, 10),
        ]
    ]
    src.save(OUT / "k1_types.csv", categories, check)
    if (
        len(data) != 3
        or sum((r["conditional_low"] <= 0 <= r["conditional_high"]) for r in data) != 3
    ):
        raise ValueError("Revisit uncertainty")
    src.save(OUT / "k1_followup.csv", followup(data), check)
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    for a in counts(cli.parse_args().check):
        print(
            a["observed_k1"],
            a["observed_placebo"],
            a["observed_mk4"],
            *(
                round(a[k], 2)
                for k in ["fewer_per_100", "conditional_low", "conditional_high"]
            ),
        )
