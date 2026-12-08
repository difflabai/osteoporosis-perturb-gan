"""Build independent US scan priorities without reading any DXA measurement."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
from cohort import table
from forecast import predict

CDC = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles"
YEARS = {"H": 2013, "J": 2017}
HASHES = {
    "DEMO_H": "f8f0cbb3085a323d4cde22349b164878fea1e64dbc404e65b5815c7816b547d7",
    "BMX_H": "fd5e9fc6e6aab0a4aee6e699f51497bbc9b62101f7f43aee924c473e38fd9442",
    "OSQ_H": "274f668c24a0e725191e2f3b09fc9e3fda6b1e51853a5cadf069ca45cb6ae716",
    "DXXFEM_H": "58a1a95ef469605647a91ee511f75c8acce5918df38333a201e79660d9821340",
    "DEMO_J": "c0b46e0345ea19404928656277c8b0d10b0cca348a9b2fe4fc3c67e8b7ee73ec",
    "BMX_J": "8d675e42d8826ac98714b2c3dd4c5138a5e353fb4424f7eff5e6db4a01ce838a",
    "OSQ_J": "e278ea3b723456a7760f5ec288e0eac199300089587c1c457eb88a2a1b99e02b",
    "DXXFEM_J": "b317e5b9f21f96c1e5a87a261611eb98822ab5eaf0f6d7811a988da8a4f3c206",
}


def module(cache, name):
    path = cache / (name + ".xpt")
    if not path.exists():
        url = CDC.format(year=YEARS[name[-1]])
        with urlopen(f"{url}/{name}.xpt", timeout=45) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != HASHES[name]:
            raise ValueError(f"Published module changed: {name}")
        cache.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Module changed: {name}")
    data = pd.read_sas(path).set_index("SEQN", verify_integrity=True)
    data.index = data.index.astype(int)
    return data


def participants(cache, cycle="J"):
    demo = module(cache, f"DEMO_{cycle}")
    wom = demo.query("RIDSTATR==2 and RIAGENDR==2 and RIDAGEYR>=60")[["RIDAGEYR"]]
    wom = wom.join(module(cache, f"BMX_{cycle}")[["BMXBMI", "BMXWT"]])
    history = ["OSQ010A", "OSQ010B", "OSQ010C", "OSQ060"]
    wom = wom.join(module(cache, f"OSQ_{cycle}")[history + ["OSQ130"]])
    keep = (
        wom[history].eq(2).all(axis=1)
        & wom.OSQ130.isin([1, 2])
        & wom.BMXBMI.between(10, 70)
        & wom.BMXWT.gt(0)
    )
    wom = wom.loc[keep].copy()
    wom["CORTIS"] = wom.OSQ130.eq(1).astype(int)
    return wom.rename(
        columns={"RIDAGEYR": "Age", "BMXBMI": "BMI", "BMXWT": "weight"}
    ).sort_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    table(predict(a.cache, participants(a.cache)), "scan_forecasts.csv", a.write)
