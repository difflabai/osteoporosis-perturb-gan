"""Reproduce parent apremilast plasma exposure bounds from two clinical PK tables."""

import argparse
import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from statistics import NormalDist
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCES = {
    "9290614": "bbfcae6e4131e00275d1895689d197763d1316d814e969288ce73256edf58d57",
    "8301552": "20d76f59c15279dc8c1ba89dc66ea44072502be6fa048d960312806edb8c4781",
    "6391542": "691aedf3cf2da1e4b6af02c14dfc18f6355eabf6099eb6ca2693da88ee22f295",
    "11239147": "c255ff7f54aef39597f027e2f72584db49c190f4ce011db4a36c5bc0adaa4e76",
}
MASS = 460.5
LEVELS = (0.1, 1.0, 10.0)
FU = (0.32, 0.10, 0.50, 1.0)


def read_source(cache, pmc):
    base = f"PMC{pmc}.1"
    path = cache / (base + ".xml")
    if not path.exists():
        url = "https://pmc-oa-opendata.s3.amazonaws.com/" + base + "/" + path.name
        with urlopen(url, timeout=75) as stream:
            raw = stream.read()
    else:
        raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCES[pmc]:
        raise ValueError(path)
    if not path.exists():
        path.write_bytes(raw)
    return ET.fromstring(raw)


def table(root):
    obj = root.findall(".//table-wrap")[1]
    if "".join(obj.find("label").itertext()).strip()[-1] != "2":
        raise ValueError("Expected Table 2")
    return [
        [re.sub(r"\s+", " ", "".join(v.itertext())).strip() for v in r]
        for r in obj.findall(".//tr")
    ]


def summaries(cache):
    out = []
    for k in SOURCES:
        root = read_source(cache, k)
        if k not in ("9290614", "8301552"):
            continue
        rows = table(root)
        if k == "9290614":
            groups = [("PSOR-011 20 mg BID", 1, 21), ("PSOR-011 30 mg BID", 2, 20)]
        else:
            groups = [("Korea 30 mg BID", 5, 12)]
        for group, j, n in groups:
            for name, measure in [
                ("Cmax", "peak"),
                ("Cmin", "predose"),
                ("AUCτ", "average"),
            ]:
                if j == 5 and measure == "predose":
                    continue
                (row,) = [r for r in rows if r[0].startswith(name)]
                if "ng" not in row[0] or "ml" not in row[0].lower():
                    raise ValueError(row)
                m = re.fullmatch(r"(\d+(?:\.\d+)?) \((\d+(?:\.\d+)?)\)", row[j])
                if m is None:
                    raise ValueError(row)
                gm, cv = map(float, m.groups())
                out.append(
                    {
                        "study": group,
                        "n": n,
                        "pmc": k,
                        "source_label": name,
                        "measure": measure,
                        "table_value": gm,
                        "gcv_pct": cv,
                        "ng_ml": gm / (12 if measure == "average" else 1),
                    }
                )
    return pd.DataFrame(out)


def intervals(ng_ml, gcv_pct, fu):
    if (
        ng_ml <= 0
        or gcv_pct < 0
        or not 0 < fu <= 1
        or not np.isfinite([ng_ml, gcv_pct, fu]).all()
    ):
        raise ValueError("Invalid exposure")
    gm = ng_ml * fu / MASS
    spread = np.exp(NormalDist().inv_cdf(0.9) * np.sqrt(np.log1p((gcv_pct / 100) ** 2)))
    return gm / spread, gm, gm * spread


def joins(groups):
    pk = []
    ratios = []
    for r in groups.itertuples(index=False):
        for f in FU:
            low, gm, high = intervals(r.ng_ml, r.gcv_pct, f)
            keys = {"study": r.study, "measure": r.measure, "free_fraction": f}
            pk.append({**keys, "p10_uM": low, "gm_uM": gm, "p90_uM": high})
            for level in LEVELS:
                ratios.append(
                    {
                        **keys,
                        "nominal_uM": level,
                        "nominal_over_gm": level / gm,
                        "within_gm": level <= gm,
                        "max_fraction_in_medium": min(1, gm / level),
                    }
                )
    return pd.DataFrame(pk), pd.DataFrame(ratios)


def save(name, df, write):
    blob = df.to_csv(index=False, float_format="%.10g", lineterminator="\n").encode()
    f = HERE / name
    if write:
        f.write_bytes(blob)
    elif f.read_bytes() != blob:
        raise ValueError(name)


def main(a):
    a.cache.mkdir(parents=True, exist_ok=True)
    groups = summaries(a.cache)
    pk, ratios = joins(groups)
    assert len(groups) == 8 and len(pk) == 32 and len(ratios) == 96
    save("reports.csv", groups, a.write)
    save("plasma.csv", pk, a.write)
    save("requirements.csv", ratios, a.write)
    print(pk[pk.free_fraction == 0.32].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    main(p.parse_args())
