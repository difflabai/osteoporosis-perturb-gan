"""Recover the complete CTX-ranked outcome counts from Swiss Figure 3."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import roc_auc_score
from source import SOURCES, table


def recover(cache, write):
    pdf = cache / "swiss.pdf"
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == SOURCES["swiss"][1]
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "roc"
        subprocess.run(
            ["pdfimages", "-f", "9", "-l", "9", "-j", str(pdf), str(prefix)], check=True
        )
        img = np.asarray(Image.open(Path(tmp) / "roc-000.jpg").convert("L"))

    def edge(fp, tp, loss):
        # Between adjacent count-grid vertices the diagonal reference is gray.
        # The empirical staircase is black. Sample the interior of each possible edge.
        interior = np.linspace(0.25, 0.75, 5)
        xx = np.broadcast_to(
            152 + (969 - 152) * (fp + (1 - loss) * interior) / 52, (5,)
        )
        yy = np.broadcast_to(672 + (42.5 - 672) * (tp + loss * interior) / 52, (5,))
        return max(
            int(img[y - 1 : y + 2, x - 1 : x + 2].min())
            for x, y in zip(xx.round().astype(int), yy.round().astype(int))
        )

    rows, fp, tp = [], 0, 0
    for position in range(1, 105):
        horiz = edge(fp, tp, 0) if fp < 52 else 255
        vert = edge(fp, tp, 1) if tp < 52 else 255
        assert (horiz < 100) != (vert < 100), (position, fp, tp, horiz, vert)
        loss = int(vert < 100)
        tp += loss
        fp += 1 - loss
        rows.append((position, loss, fp, tp, horiz, vert))
    assert fp == tp == 52
    ranked = pd.DataFrame(
        rows,
        columns=[
            "descending_ctx_position",
            "spine_loss",
            "cumulative_controls",
            "cumulative_losses",
            "horizontal_gray",
            "vertical_gray",
        ],
    )
    assert (
        round(roc_auc_score(ranked.spine_loss, -ranked.descending_ctx_position), 3)
        == 0.674
    )
    assert (
        round(((ranked.cumulative_losses - ranked.cumulative_controls) / 52).max(), 3)
        == 0.346
    )
    table(ranked, "roc_order.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    recover(a.cache, a.write)
