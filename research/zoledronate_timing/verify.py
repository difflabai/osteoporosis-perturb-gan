"""Independently read square markers from a full-page render and replay window scores."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import find_objects, label
from scipy.optimize import linear_sum_assignment

from events import HERE, SHA


def render_check(pdf, events):
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == SHA
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "page"
        subprocess.run(
            [
                "pdftoppm",
                "-r",
                "216",
                "-f",
                "6",
                "-l",
                "6",
                "-singlefile",
                "-png",
                str(pdf),
                str(out),
            ],
            check=True,
        )
        page = np.asarray(Image.open(out.with_suffix(".png")).convert("L"))
    assert page.shape == (2373, 1786)
    ticks = [
        (s[0].start + s[0].stop - 1) / 2 + 1150
        for s in find_objects(label(page[1150:1960, 273] < 130)[0])
    ]
    assert len(ticks) == 6
    marks, _ = label(page[1190:1959, 360:1470] < 145, np.ones((3, 3)))
    rows = []
    for i, (y, x) in enumerate(find_objects(marks), 1):
        h, w = y.stop - y.start, x.stop - x.start
        if not (8 <= h <= 22 and 8 <= w <= 22):
            continue
        mask = marks[y, x] == i
        square = all(
            c.any()
            for c in [mask[:2, :2], mask[:2, -2:], mask[-2:, :2], mask[-2:, -2:]]
        )
        filled = mask[h // 2, w // 2]
        cx = (x.start + x.stop - 1) / 2 + 360
        cy = (y.start + y.stop - 1) / 2 + 1190
        arm = ["6M", "9M", "OBS", "OBS-BP"][np.searchsorted([665, 950, 1240], cx)]
        month = (ticks[-1] - cy) * 30 / (ticks[-1] - ticks[0])
        rows.append((arm, cx, month, square, filled))
    read = pd.DataFrame(rows, columns=["arm", "cx", "month", "square", "filled"])
    assert len(read) == len(events) == 87
    errors = []
    for arm, primary in events.groupby("arm"):
        other = read[read.arm == arm]
        assert len(primary) == len(other)
        a = primary[["x", "month_from_baseline"]].to_numpy()
        a[:, 0] = 159 + a[:, 0] * 0.72
        b = other[["cx", "month"]].to_numpy()
        # Compare location alone before inspecting fill or the four-corner test.
        shifts = a[:, None, :] - b[None, :, :]
        dist = np.hypot(shifts[:, :, 0], 25 * shifts[:, :, 1])
        l, r = linear_sum_assignment(dist)
        delta = np.abs(shifts[l, r])
        assert delta[:, 0].max() < 4
        errors.extend(delta[:, 1])
        np.testing.assert_array_equal(
            primary.iloc[l].trigger == "density", other.iloc[r].square
        )
        np.testing.assert_array_equal(
            primary.iloc[l].status == "first", other.iloc[r].filled
        )
    assert max(errors) < 0.06
    print(
        f"87 event locations and fill states, all {read.square.sum()} density-only markers, maximum date difference {max(errors):.3f} months"
    )


def probabilities(events):
    source = events.query("arm in ['6M','9M'] and status == 'repeat'")
    target = events.query("arm in ['OBS','OBS-BP'] and status == 'repeat'")
    stored = pd.read_csv(HERE / "window_probabilities.csv")
    scored = pd.read_csv(HERE / "decisions.csv")
    for method in ["primary", "challenger"]:
        for offset in [-0.5, 0, 0.5]:
            edges = np.array([6, 12, 18, 24]) + offset
            ps = []
            for trigger, block in source.groupby("trigger"):
                draws = []
                for seed in [22, 251]:
                    with np.load(
                        HERE / "weights" / f"{trigger}-{method}-{seed}.npz"
                    ) as weights:
                        draws.extend(
                            weights["draws_3000"].astype(float).ravel() * weights["sd"]
                            + weights["mean"]
                        )
                cdf = [(np.asarray(draws) < edge).mean() for edge in edges]
                p = np.diff([0.0, *cdf, 1.0])
                ps.append(p * len(block) / len(source))
                query = stored.query(
                    "method == @method and offset == @offset and seed == 'ensemble' and updates == 3000"
                )
                cols = ["w1", "w2", "w3", "w4", "w5"]
                np.testing.assert_allclose(
                    p, query[query.trigger == trigger][cols].iloc[0], atol=1e-9
                )
                if trigger == "density":
                    chosen = np.argsort(-p, kind="stable")[:2]
            np.testing.assert_allclose(
                np.sum(ps, axis=0),
                query[query.trigger == "any"][cols].iloc[0],
                atol=1e-9,
            )
            for arm, group in target.groupby("arm"):
                observed = group.month_from_baseline.to_numpy()
                window = (observed[:, None] >= edges).sum(axis=1)
                kept = np.logical_or(
                    group.trigger != "density", np.isin(window, chosen)
                )
                row = scored.query(
                    "method == @method and offset == @offset and seed == 'ensemble' and updates == 3000 and arm == @arm and budget == 2"
                ).iloc[0]
                assert row.all_captured == kept.sum() and row.chosen == "-".join(
                    str(i + 1) for i in sorted(chosen)
                )
    print(
        "Replayed ensemble probabilities and retained triggers from empirical CDFs at all boundary offsets."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    events = pd.concat(
        [pd.read_csv(HERE / f"{split}_events.csv") for split in ["source", "target"]],
        ignore_index=True,
    )
    render_check(p.parse_args().pdf, events)
    probabilities(events)
