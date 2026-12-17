"""Retrieve source CIDs as complete structure keys from PubChem."""

import csv
import io
import sys
import time
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import requests

URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/"


def batch(ids, folder):
    p = folder / f"cid-{ids[0]}-{ids[-1]}.csv"
    for attempt in range(4):
        try:
            if p.exists():
                payload = p.read_text()
            else:
                r = requests.get(
                    URL + ",".join(ids) + "/property/InChIKey/CSV", timeout=35
                )
                r.raise_for_status()
                payload = r.text
                time.sleep(
                    0.6 if "Green" in r.headers.get("X-Throttling-Control", "") else 1
                )
            lines = list(csv.DictReader(io.StringIO(payload)))
            if [r["CID"] for r in lines] != ids:
                raise ValueError("Unexpected ID change")
            p.write_text(payload)
            return lines
        except (requests.RequestException, ValueError) as exc:
            print(ids[0], type(exc).__name__, attempt, flush=True)
            if len(ids) == 1 and attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
            if len(ids) > 1 and attempt > 0:
                i = len(ids) // 2
                return batch(ids[:i], folder) + batch(ids[i:], folder)


def col(g, k):
    x = g[k]
    if isinstance(x, h5py.Group):
        h = col(x, "categories")
        return np.append(h, None)[x["codes"][:]]
    return x.asstr()[:] if x.dtype.kind == "O" else x[:]


def tab(h, group="obs"):
    g = h[group]
    return pd.DataFrame({k: col(g, k) for k in g})


def companion(folder):
    frames = []
    for n in (1, 2):
        with h5py.File(folder / f"vc{n}.h5ad") as h:
            x = tab(h)
        x["run"] = n
        frames.append(x)
    x = pd.concat(frames, ignore_index=True)
    x.is_control = x.is_control.astype(bool)
    return x


def main(folder):
    cid = sorted(
        pd.read_parquet(folder / "drug_metadata.parquet", use_threads=False).cid,
        key=int,
    )
    assert len(cid) == len(set(cid)) == 11642
    out = []
    for i in range(0, len(cid), 300):
        out.extend(batch(cid[i : i + 300], folder))
        print(len(out), flush=True)
    pd.DataFrame(out).to_csv(folder / "keys.csv", index=False)
    with h5py.File(folder / "deseq2.h5ad") as h:
        rows = h["obs/_index"].asstr()[:]
    rest = sorted({r.split("::")[0] for r in rows} - set(cid), key=int)
    assert len(rest) == 735
    additional = []
    for i in range(0, len(rest), 300):
        additional.extend(batch(rest[i : i + 300], folder))
    pd.DataFrame(additional).to_csv(folder / "extra.csv", index=False)
    v = companion(folder)
    more = sorted(
        set(v.loc[~v.is_control, "pubchem_cid"].dropna().astype(int).astype(str))
        - set(cid),
        key=int,
    )
    assert len(more) == 3757
    extra = []
    for i in range(0, len(more), 300):
        extra.extend(batch(more[i : i + 300], folder))
    pd.DataFrame(extra).to_csv(folder / "vckeys.csv", index=False)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
