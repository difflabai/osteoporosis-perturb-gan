"""Recover the three illustrated donor series and test low-dose curve extrapolation."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from digitize import PDF_SHA
from forecast import table
from PIL import Image
from scipy.ndimage import correlate
from scipy.optimize import minimize_scalar

# Approximate centers on a 1350-by-337 preview. Local template matching uses the
# original embedded 2084-pixel-wide raster. Dose order follows the labeled log axis.
PANELS = [
    (
        [0.03, 0.1, 0.3, 1, 3, 10, 30, 50, 100],
        [159, 205, 246, 292, 333, 379, 420, 440, 466],
        [157, 206, 222, 259, 268, 273, 275, 281, 282],
        [442, 374, 306, 238, 169, 101],
        [0, 1, 2, 3, 4, 5],
        208,
    ),
    (
        [0.03, 0.1, 0.3, 1, 3, 10, 50],
        [590, 636, 678, 724, 766, 812, 873],
        [124, 138, 160, 233, 266, 279, 282],
        [445, 359, 273, 187, 102],
        [0, 2, 4, 6, 8],
        166,
    ),
    (
        [0.03, 0.1, 0.3, 1, 3, 10, 30, 50, 100],
        [1024, 1070, 1111, 1157, 1199, 1245, 1287, 1307, 1333],
        [162, 148, 157, 173, 169, 202, 229, 233, 246],
        [444, 329, 215, 100],
        [0, 5, 10, 15],
        233,
    ),
]


def extract(pdf):
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == PDF_SHA
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "5",
                "-l",
                "5",
                "-png",
                str(pdf),
                str(Path(tmp) / "figure"),
            ],
            check=True,
        )
        im = Image.open(Path(tmp) / "figure-000.png").convert("L")
        assert im.size == (2084, 2200)
        gray = np.asarray(im)[:520]
    gy, gx = np.mgrid[-10:11, -10:11]
    radius = np.hypot(gy, gx)
    core = (radius <= 5.6).astype(float)
    ring = ((radius >= 7.5) & (radius <= 9.5)).astype(float)
    response = correlate(
        1 - gray.astype(float) / 255,
        core / core.sum() - ring / ring.sum(),
        mode="constant",
    )
    rows = []
    for donor, (doses, xpos, ypos, ticks, values, dotted) in enumerate(PANELS, 1):
        calibration = np.polyfit(ticks, values, 1)
        baseline = np.polyval(calibration, dotted)
        for dose, x0, y0 in zip(doses, xpos, ypos, strict=True):
            x = round(x0 * 2084 / 1350)
            y = round(y0 * 520 / 337)
            window = response[y - 4 : y + 5, x - 4 : x + 5]
            dy, dx = np.unravel_index(window.argmax(), window.shape)
            xx, yy = x + dx - 4, y + dy - 4
            value = np.polyval(calibration, yy)
            rows.append((donor, dose, int(xx), int(yy), baseline, value))
    return pd.DataFrame(
        rows,
        columns=[
            "donor_example",
            "coating_um",
            "x_px",
            "y_px",
            "vehicle_eroded_pct",
            "eroded_pct",
        ],
    )


def predict_curve(dose, base, plateau, log_ic):
    return plateau + (base - plateau) * np.exp(-np.log(2) * dose / 10**log_ic)


def fit(dose, response, base):
    # For each half-concentration solve the least-squares plateau analytically.
    # Endpoints in the log search cover 1e-4 to 1e4 µM to expose weak identification.
    def profile(log_ic):
        remaining = np.exp(-np.log(2) * dose / 10**log_ic)
        strength = 1 - remaining
        plateau = np.clip(
            strength @ (response - base * remaining) / (strength @ strength), 0, base
        )
        errors = base * remaining + plateau * strength - response
        return errors @ errors, plateau

    grid = np.linspace(-4, 4, 801)
    i = int(np.argmin([profile(z)[0] for z in grid]))
    opt = minimize_scalar(
        lambda z: profile(z)[0],
        bounds=(grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]),
        method="bounded",
    )
    value = opt.x
    return profile(value)[1], value


def compute(pdf, write):
    series = extract(pdf)
    table(series, "example_measurements.csv", write)
    pred = []
    plateau_ranges = []
    for donor, d in series.groupby("donor_example"):
        c = d.coating_um.to_numpy()
        y = d.eroded_pct.to_numpy()
        base = d.vehicle_eroded_pct.iloc[0]
        low = c <= 1
        # At each fixed plateau, minimize the error at the four low doses.
        # One y-axis pixel is a display-resolution sensitivity, not a confidence interval.
        ticks, values = PANELS[donor - 1][-3:-1]
        pixel_pp = abs(np.polyfit(ticks, values, 1)[0])
        plateau_grid = np.linspace(0, base, 101)
        log_grid = np.linspace(-4, 4, 1601)
        predicted = predict_curve(
            c[low][None, None, :],
            base,
            plateau_grid[:, None, None],
            log_grid[None, :, None],
        )
        rmse = np.sqrt(np.mean((predicted - y[low]) ** 2, axis=2))
        minima = rmse.min(axis=1)
        near = minima <= minima.min() + pixel_pp
        at_10 = predict_curve(10, base, plateau_grid, log_grid[rmse.argmin(axis=1)])
        plateau_ranges.append(
            (
                donor,
                pixel_pp,
                minima.min(),
                plateau_grid[near].min(),
                plateau_grid[near].max(),
                at_10[near].min(),
                at_10[near].max(),
            )
        )
        for method, mask in [
            ("through_1uM", low),
            ("full_curve", np.ones(len(d), dtype=bool)),
            ("carry_forward", low),
        ]:
            if method == "carry_forward":
                plateau, log_ic = np.nan, np.nan
                fitted = np.full_like(c, y[low][-1])
            else:
                plateau, log_ic = fit(c[mask], y[mask], base)
                fitted = predict_curve(c, base, plateau, log_ic)
            for dose, obs, v in zip(c[~low], y[~low], fitted[~low], strict=True):
                pred.append(
                    (
                        donor,
                        method,
                        dose,
                        base,
                        plateau,
                        10**log_ic,
                        obs,
                        v,
                        abs(v - obs),
                    )
                )
    table(
        pd.DataFrame(
            plateau_ranges,
            columns=[
                "donor_example",
                "one_pixel_pp",
                "min_low_dose_rmse_pp",
                "plateau_min_pct",
                "plateau_max_pct",
                "prediction_at_10_min_pct",
                "prediction_at_10_max_pct",
            ],
        ),
        "plateau_sensitivity.csv",
        write,
    )
    forecast = pd.DataFrame(
        pred,
        columns=[
            "donor_example",
            "method",
            "coating_um",
            "vehicle_eroded_pct",
            "plateau_pct",
            "curve_ic50_um",
            "observed_pct",
            "predicted_pct",
            "absolute_error_pp",
        ],
    )
    table(forecast, "example_extrapolation.csv", write)
    summary = (
        forecast.groupby(["donor_example", "method"])
        .agg(
            heldout_high_doses=("coating_um", "size"),
            error_pp=("absolute_error_pp", "mean"),
            plateau_pct=("plateau_pct", "first"),
            ic50_um=("curve_ic50_um", "first"),
        )
        .reset_index()
    )
    table(summary, "example_errors.csv", write)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    compute(args.pdf, args.write)
