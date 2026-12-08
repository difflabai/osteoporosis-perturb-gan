"""Read the Glasgow service data and define training and near-threshold patients."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FEATURES = ["age", "female", "bmi", "bmi_missing"]
URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=info:doi/10.1371/journal.pone.0198006.s001"
SHA = "99724b6a7c9c4a6de0b39a33ed10c9e47727d5c8c17cd0e1c37332bf53a84e08"
HORIZON = 24.0


def source(cache):
    path = cache / "study.xlsx"
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        with urlopen(URL, timeout=45) as response:
            data = response.read()
        assert hashlib.sha256(data).hexdigest() == SHA
        path.write_bytes(data)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    return path


def baseline(cache):
    names = {
        "ID": "id",
        "Gender": "female",
        "Age_Fx1": "age",
        "BMI": "bmi",
        "Tlow": "score",
        "Clas_Fx1": "site",
        "BPorOther": "recommend",
    }
    frame = pd.read_excel(source(cache), usecols=list(names)).rename(columns=names)
    assert len(frame) == 5011 and frame.id.is_unique
    assert frame.groupby("recommend").size().tolist() == [2477, 2534]
    assert pd.crosstab(frame.site, frame.recommend).values.tolist() == [
        [1810, 1363],
        [513, 620],
        [154, 551],
    ]
    frame.index = pd.Index(frame.index + 2, name="workbook_row")
    frame = frame.query("age >= 60 and site == 0").copy()
    frame["distance"] = (frame.score + 2).round(6)
    frame["eligible"] = frame.distance <= 0
    frame["held"] = frame.distance.abs() <= 0.75
    frame["bmi_missing"] = frame.bmi.isna().astype(int)
    observed = frame.bmi.dropna()
    assert observed.between(10, 80).all()
    frame.bmi = frame.bmi.fillna(frame.loc[~frame.held, "bmi"].median())
    return frame.drop(columns=["id", "site"])


def followup(cache, rows):
    cols = {
        "Fx2": "fracture",
        "Died": "died",
        "TimeFU_cen": "fracture_month",
        "TimeFU2_cen": "death_month",
    }
    frame = pd.read_excel(source(cache), usecols=list(cols)).rename(columns=cols)
    frame.index += 2
    data = frame.loc[rows].copy()
    assert (
        data.notna().all().all()
        and data.fracture.isin([0, 1]).all()
        and data.died.isin([0, 1]).all()
    )
    assert data[["fracture_month", "death_month"]].min().min() >= 0
    return data


def endpoint(follow, death=False):
    if death:
        return follow.death_month.to_numpy(), follow.died.to_numpy(int)
    # 1 = subsequent fracture, 2 = death without fracture, 0 = administratively censored.
    status = np.where(follow.fracture == 1, 1, 2 * follow.died)
    return follow.fracture_month.to_numpy(), status


def censor_weights(time, status):
    """IPCW case/control weights using G just before each observed time or horizon."""
    n = len(time)
    times, group, counts = np.unique(time, return_inverse=True, return_counts=True)
    at_risk = n - np.r_[0, counts.cumsum()[:-1]]
    lost = np.bincount(group, weights=status == 0, minlength=len(times))
    survival = np.r_[1.0, np.cumprod(1.0 - lost / at_risk)]
    horizon = np.minimum(time, HORIZON)
    before = survival[np.searchsorted(times, horizon, side="left")]
    assert (before > 0).all()
    case = (status == 1) & (time <= HORIZON)
    known = (time >= HORIZON) | (status != 0)
    return case.astype(float), known.astype(float) / before


def training(cache):
    frame = baseline(cache).query("not held")
    y, w = censor_weights(*endpoint(followup(cache, frame.index)))
    values = np.column_stack([frame[FEATURES], y * w])
    ids = frame.index.to_numpy()
    digest = hashlib.sha256(
        ids.astype("<i8").tobytes() + values.astype("<f8").tobytes()
    ).hexdigest()
    return values, ids, digest, y, w


def table(name, frame, write):
    path = HERE / name
    body = pd.DataFrame(frame).to_csv(
        index=False, float_format="%.11g", lineterminator="\n"
    )
    if write:
        path.write_text(body)
    else:
        assert path.read_text() == body, name
