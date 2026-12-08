"""Load the pinned public dataset with separate access to predictors and outcomes."""

import hashlib
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
COMMIT = "15dc13bfc085192d863884c466f36654183c885b"
FILES = {
    "resident_year.csv": (
        f"https://raw.githubusercontent.com/jabenitez88/nursing-home-fall-risk-ml-public/{COMMIT}/data/processed/person_year_dataset.csv",
        "f9c3f24edb634f291c6cbb7496f988adc55899cc5fb37dbc418f3a03e345ff2f",
    ),
    "finch.xml": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC8649897.1/PMC8649897.1.xml",
        "6c33c8c5d805c5ea0b4bd7099c5297d86a6260f4e6c4bacc35bb6436a897d66a",
    ),
}
PREDICTORS = ["PERSON_ID", "YEAR_T", "AGE_T", "FALL_COUNT_T", "MEAN_FALLS_OBSERVED_T"]


def document(cache, name):
    path = cache / name
    url, digest = FILES[name]
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(
            Request(url, headers={"User-Agent": "DiffLab-Research/1.0"}), timeout=45
        ) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Public file changed: {name}")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path


def residents(cache):
    data = pd.read_csv(document(cache, "resident_year.csv"), usecols=PREDICTORS)
    assert (
        not data.duplicated(["PERSON_ID", "YEAR_T"]).any()
        and not data.isna().any().any()
    )
    data.index.name = "source_row"
    data["fold"] = data.PERSON_ID.map(
        lambda pid: int(hashlib.sha256(pid.encode()).hexdigest()[:8], 16) % 4
    )
    return data


def outcomes(cache, rows):
    # CSV data row zero is source file line two. Read labels only for requested rows.
    take = set(rows)
    result = pd.read_csv(
        document(cache, "resident_year.csv"),
        usecols=["PERSON_ID", "YEAR_T", "FALL_COUNT_NEXT_YEAR"],
        skiprows=lambda line: line > 0 and line - 1 not in take,
    )
    result.index = pd.Index(sorted(take), name="source_row")
    return result


def features(data):
    return np.column_stack(
        [data.AGE_T, np.log1p(data.FALL_COUNT_T), np.log1p(data.MEAN_FALLS_OBSERVED_T)]
    )


def split(cache, fold):
    data = residents(cache)
    train = data[(data.YEAR_T <= 2014) & (data.fold != fold)]
    test = data[(data.YEAR_T >= 2015) & (data.fold == fold)]
    assert not set(train.PERSON_ID).intersection(test.PERSON_ID)
    label = outcomes(cache, train.index)
    assert label[["PERSON_ID", "YEAR_T"]].equals(train[["PERSON_ID", "YEAR_T"]])
    count = label.FALL_COUNT_NEXT_YEAR.to_numpy()
    assert np.all(count >= 0) and np.array_equal(count, count.astype(int))
    raw = np.column_stack([features(train), np.log1p(count)])
    digest = hashlib.sha256(np.asarray(raw, dtype="<f8").tobytes()).hexdigest()
    return train, test, count, raw, digest


def csv_file(frame, name, write):
    path = HERE / name
    data = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n").encode()
    if write:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"Result changed: {name}")
