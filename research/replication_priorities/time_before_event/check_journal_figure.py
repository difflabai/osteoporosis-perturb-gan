"""Read the vector paths in HORIZON PFT Figure 2B as an independent sensitivity check."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
import pymupdf
from precision import landmarks, read, summarize

HERE = Path(__file__).resolve().parent
PDF = "https://bpno.dk/wp-content/uploads/2023/11/nejmoa067312_Pivotal-study-2007.pdf"
DIGEST = "ef0bbed314c7af056e3309532eaa9fa2f5741d99ae6546481dfc3ee7ccd37db8"


def points(items):
    result = []
    for kind, *coords in items:
        if not all(130 < p.x < 290 and 248 < p.y < 356 for p in coords):
            continue
        if kind == "l":
            result.extend(coords)
        elif kind == "c":
            a, b, c, d = np.asarray(coords)
            for t in np.linspace(0, 1, 17):
                result.append(
                    (1 - t) ** 3 * a
                    + 3 * (1 - t) ** 2 * t * b
                    + 3 * (1 - t) * t**2 * c
                    + t**3 * d
                )
        else:
            raise ValueError("Unexpected drawing operation")
    values = np.array(result)
    # Horizontal and vertical strokes can repeat or slightly reverse x as the
    # journal artwork rounds corners. Read them in their drawn order.
    return np.maximum.accumulate(values[:, 0]), values[:, 1]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.pdf:
        data = args.pdf.read_bytes()
    else:
        with urlopen(PDF, timeout=40) as stream:
            data = stream.read()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Journal PDF digest differs")
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        drawings = doc[8].get_drawings()
    t = np.linspace(0, 36, 257)
    # Read x from the labeled six-month tick marks and y from the 0 and 1 percent ticks.
    ticks = [138.903, 162.461, 184.407, 205.945, 227.850, 249.729, 271.787]
    x = np.interp(t, np.arange(0, 37, 6), ticks)
    arms = []
    for idx in (4, 5):
        xp, yp = points(drawings[idx]["items"])
        incidence = np.interp(x, np.r_[ticks[0], xp], np.r_[355.084, yp])
        arms.append((355.084 - incidence) / (355.084 - 320.840))
    active, control = arms
    gain = (control - active) / 100
    days = np.dot(np.diff(t), (gain[1:] + gain[:-1]) / 2) * 365.25 / 12
    frame = pd.DataFrame(
        [
            {
                "active_risk_pct": active[-1],
                "control_risk_pct": control[-1],
                "difference_days": days,
            }
        ]
    )
    # Corners in the journal vector artwork occasionally slope back up. Enforce
    # nonincreasing survival for the Greenwood calculation and preserve the
    # original unsmoothed journal readout above.
    risk = read("at_risk")
    g = np.unique(np.r_[t, risk.index])
    curves = pd.DataFrame(
        np.minimum.accumulate(1 - np.array(arms).T / 100, axis=0),
        index=t,
        columns=["active", "control"],
    )
    sensitivity = pd.DataFrame(
        [
            {
                "risk_counts": mode,
                **summarize(g, landmarks(curves, g), risk, 365.25 / 12, mode),
            }
            for mode in ("interpolated", "smaller_count", "larger_count")
        ]
    )
    for name, table in [("journal_figure", frame), ("journal_precision", sensitivity)]:
        result = table.to_csv(index=False, float_format="%.8f")
        path = HERE / (name + ".csv")
        if args.write:
            path.write_text(result)
        elif path.read_text() != result:
            raise ValueError(f"{name} sensitivity differs")


if __name__ == "__main__":
    main()
