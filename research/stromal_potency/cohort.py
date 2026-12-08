"""Read the OSF deposit in stages, using one row per source donor."""

import hashlib
import os
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
SOURCES = {
    "PrimaryDifferentiation.txt": (
        "6802a00638e9ec7777c104da",
        "821ec33fbdedd90211f6033043f47a908a76eb71bf576a105d822277ae51d1fd",
    ),
    "SurfaceMarker_MSC.txt": (
        "6802a005d8f40d7c27fe2a3f",
        "4fa809bc5ee3b91e6681d873b4168b166c42d4da2c89f1fd9544b689443bfe8d",
    ),
    "Sorting_MSC.txt": (
        "6802a0012ef864ae62fe2b2f",
        "8fce3d3bb19639173e35629265e9a5708d3951287eee89cfea0c2cf50b5d5283",
    ),
}


def source(cache, name="PrimaryDifferentiation.txt"):
    code, digest = SOURCES[name]
    path = cache / name
    if not path.is_file():
        cache.mkdir(exist_ok=True, parents=True)
        url = f"https://files.osf.io/v1/resources/s8nfb/providers/osfstorage/{code}"
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != digest:
            raise ValueError(f"Unexpected download for {name}")
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(response.content)
        tmp.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected cached data for {name}")
    return path


def design(cache):
    data = pd.read_csv(
        source(cache),
        sep="\t",
        usecols=["Donor", "Implant", "ALP", "ITGA11", "MFI_ITGA11"],
    )
    assert data.Donor.is_unique and data.Implant.value_counts().to_dict() == {
        0: 36,
        1: 8,
    }
    return data


def outcomes(cache, implant, column):
    rows = design(cache)
    skip = (rows.index[rows.Implant != implant] + 1).tolist()
    return pd.read_csv(
        source(cache), sep="\t", skiprows=skip, usecols=["Donor", column]
    )


def training(cache):
    data = (
        design(cache)
        .query("Implant == 0")
        .merge(outcomes(cache, 0, "AZR"), on="Donor", validate="one_to_one")
        .dropna(subset=["ALP", "AZR"])
        .sort_values("Donor")
    )
    assert len(data) == 34
    raw = data[["ALP", "AZR"]].to_numpy(dtype=float)
    ids = np.array(data.Donor.tolist())
    digest = hashlib.sha256(
        "\n".join(ids).encode() + raw.astype("<f8").tobytes()
    ).hexdigest()
    return raw, ids, digest


def table(name, frame, write):
    path = HERE / name
    content = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        path.write_text(content)
    elif content != path.read_text():
        raise AssertionError(name)
