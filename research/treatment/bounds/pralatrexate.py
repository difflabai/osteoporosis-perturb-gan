"""Stress-test the rounded mean and binding assumption in PDX-008."""

import argparse

from resolve import HERE, audit, profiles, span


def review():
    p = [
        r
        for r in audit.read(HERE / "clinical.csv")
        if r["key"] == "CHEMBL1201746" and r["active"] == "True"
    ]
    if len(p) != 1:
        raise ValueError("Expected one combined mean")
    observed = p[0]
    assert observed["peak_units"] == "ng/mL" and float(observed["peak_low"]) == 6000
    m = float(observed["parent_MW"])
    steps = audit.windows(profiles()[observed["key"]])
    cases = [
        ("reported estimate", 6000, 6000, 67, 67),
        ("rounding stress", 5500, 6500, 66.5, 67.5),
        ("wide binding stress", 5500, 6500, 62, 72),
        ("wider binding stress", 5500, 6500, 57, 77),
    ]
    rows = []
    for name, low, high, b0, b1 in cases:
        a = low / m * (100 - b1) / 100
        b = high / m * (100 - b0) / 100
        for _, h, l, call in span(steps, a, b):
            rows.append(
                {
                    "scenario": name,
                    "total_min_ng_ml": low,
                    "total_max_ng_ml": high,
                    "binding_min_pct": b0,
                    "binding_max_pct": b1,
                    "free_low_uM": a,
                    "free_high_uM": b,
                    "high": h["dose"],
                    "low": l["dose"],
                    "high_score": h["score"],
                    "low_score": l["score"],
                    "growth_test": h["anchor"],
                    "median_growth": h["panel"],
                    "result": call,
                }
            )
    return audit.dump(rows)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--check", action="store_true")
    text = review()
    path = HERE / "pralatrexate.csv"
    if args.parse_args().check:
        if text != path.read_text():
            raise ValueError(path)
    else:
        path.write_text(text)
