"""Reconcile the public cohort, its two outcome groupings and the cited article."""

import argparse
import hashlib
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from scipy.stats.contingency import odds_ratio

HERE = Path(__file__).resolve().parent
FILES = {
    "BPdata.txt": "1221d54db44c949df27906191d88d43fa06486f2cf24518a282e69de72c9a469",
    "BPpaper.txt": "86db9d51e15fdf4962b1d2a965e282efdf56c3fc175c07ef352b0df236634208",
    "article.xml": "aeabf955cfd016c9235bc9cbfeafa990b8a376f76ee38a3d13214a3f776e44f8",
}
ALLELES = {
    "SOST": "CT",
    "PTH": "CT",
    "FGF2": "TG",
    "FDPS": "TG",
    "GGPS1": "TC",
    "LRP5": "CT",
}
GENES = list(ALLELES)
BASE = ["AGE", "AGEMP", "HEIGHT", "WEIGHT", "BMI", "BMDL1"]
SEED = 12062026


def checked(folder, name):
    raw = (folder / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[name]:
        raise ValueError(f"Unexpected source {name}")
    return folder / name


def save(filename, frame, write):
    dest = HERE / filename
    table = frame.to_csv(index=False, float_format="%.11g")
    if write:
        dest.write_text(table)
    else:
        assert dest.read_text() == table, filename


def load(folder):
    z = pd.read_csv(
        checked(folder, "BPpaper.txt"), sep="\t", encoding="latin1", dtype=str
    )
    assert z.shape == (201, 23) and not z.duplicated().any()
    for k in z.columns:
        if k not in ["NATION", *GENES]:
            z[k] = pd.to_numeric(z[k].str.strip().str.replace(",", ".", regex=False))
    assert z.GROUP.value_counts().to_dict() == {
        0: 122,
        1: 79,
    } and z.NATION.value_counts().to_dict() == {"BY": 73, "LT": 128}
    for gene, (a, b) in ALLELES.items():
        mapping = {f"{a}/{a}": 0, f"{b}/{b}": 2, f"{a}/{b}": 1, f"{b}/{a}": 1}
        assert set(z[gene].dropna()) <= set(mapping)
        z[gene] = z[gene].map(mapping)
    assert (
        z.FGF2.isna().sum() == 2
        and z[[k for k in BASE + GENES if k != "FGF2"]].notna().all().all()
    )
    z["lumbar"] = 100 * (z.BMDL2 / z.BMDL1 - 1)
    z["femoral"] = 100 * (z.BMDF2 / z.BMDF1 - 1)
    np.testing.assert_allclose(z.lumbar, z.DELTAL, rtol=0, atol=0.00051)
    np.testing.assert_allclose(z.femoral, z.DELTAF, rtol=0, atol=0.0051, equal_nan=True)
    np.testing.assert_allclose(z.lumbar * 12 / z.PERIOD, z.TRENDL, rtol=0, atol=0.0051)
    np.testing.assert_allclose(z.PERIOD / 12, z.PERYR, rtol=0, atol=0.0051)
    assert np.all(
        (z.GROUP.eq(1) & (z.lumbar < -3.1)) | (z.GROUP.eq(0) & (z.lumbar > 3.1))
    )
    assert z.PERIOD.between(12, 48).all() and z.femoral.notna().sum() == 139
    return z


def populations(z):
    yield "both", z
    yield from z.groupby("NATION")


def basic(z):
    for site, a in populations(z):
        for label, g in [("all", a), *a.groupby("GROUP")]:
            yield {
                "sample": site,
                "group": label,
                "n": len(g),
                "losses": int(g.GROUP.sum()),
                "months": g.PERIOD.mean(),
                "median_months": g.PERIOD.median(),
                "min_months": g.PERIOD.min(),
                "max_months": g.PERIOD.max(),
                "in_12_24": int(g.PERIOD.between(12, 24).sum()),
                "baseline_spine": g.BMDL1.mean(),
                "end_spine": g.BMDL2.mean(),
                "pct_lumbar": g.lumbar.mean(),
                "smallest_pct": g.lumbar.min(),
                "largest_pct": g.lumbar.max(),
                "pct_above_abs_3_1": (g.lumbar.abs() > 3.1).sum(),
                "per_year_above_abs_3_1": (g.TRENDL.abs() > 3.1).sum(),
                "density_above_abs_3_1": ((g.BMDL2 - g.BMDL1).abs() > 3.1).sum(),
                "neck_paired": g.femoral.count(),
                "neck_pct": g.femoral.mean(),
                "missing_FGF2": g.FGF2.isna().sum(),
                "duplicate_numeric_rows": g.duplicated().sum(),
            }


def tables(z):
    for site, d in populations(z):
        for gene, label, case, reference in [
            ("GGPS1", "abstract", d.GGPS1 >= 1, d.GGPS1 == 0),
            ("GGPS1", "results", d.GGPS1 <= 1, d.GGPS1 == 2),
            ("FDPS", "GG_vs_TT", d.FDPS == 2, d.FDPS == 0),
            ("FDPS", "GG_vs_other", d.FDPS == 2, d.FDPS != 2),
            ("FDPS", "GT_vs_TT", d.FDPS == 1, d.FDPS == 0),
        ]:
            assert not np.any(case & reference)
            matrix = np.array(
                [[np.sum(r & d.GROUP.eq(k)) for k in (1, 0)] for r in (case, reference)]
            )
            est, p = fisher_exact(matrix)
            result = odds_ratio(matrix)
            l, h = result.confidence_interval()
            yield {
                "sample": site,
                "gene": gene,
                "coding": label,
                "exposed_loss": matrix[0, 0],
                "exposed_gain": matrix[0, 1],
                "reference_loss": matrix[1, 0],
                "reference_gain": matrix[1, 1],
                "crude_OR": est,
                "conditional_OR": result.statistic,
                "conditional_low": l,
                "conditional_high": h,
                "fisher_two_sided": p,
            }


def publication(z, folder):
    root = ET.parse(checked(folder, "article.xml"))
    table = root.find(".//table-wrap[@id='pone.0221511.t002']")
    assert table is not None
    excerpt = " ".join("".join(root.find(".//abstract").itertext()).split())
    assert "C/C+C/T" in excerpt and "rs10925503" in excerpt
    rows = []
    for c in list(table.iter("tr"))[2:]:
        entry = [" ".join("".join(k.itertext()).split()) for k in c]
        if len(entry) >= 6:
            gene = entry[0].split()[0].removesuffix("c")
            label = entry[1]
            percent = entry[2], entry[4]
        else:
            label = entry[0]
            percent = entry[1], entry[2]
        assert gene in ALLELES
        counts = [a.split("/").count(ALLELES[gene][-1]) for a in label.split("+")]
        for group, txt in zip((1, 0), percent, strict=True):
            x = z.loc[z.GROUP.eq(group), gene].dropna()
            n = x.isin(counts).sum()
            value = n * 100 / len(x)
            reported = float(txt)
            rows.append(
                {
                    "gene": gene,
                    "genotype": label,
                    "group": group,
                    "n_known": len(x),
                    "count": n,
                    "paper_pct": reported,
                    "recomputed_pct": value,
                    "abs_difference_pp": abs(value - reported),
                }
            )
    out = pd.DataFrame(rows)
    assert (
        out.groupby(["gene", "group"])["count"].sum()
        == out.groupby(["gene", "group"]).n_known.first()
    ).all()
    return out


def response_weights():
    path = HERE.parent / "current_v17/recon_vectors.csv.gz"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "c1df3ee0bc60f25d179d0fe798dd1d08698d9581f96eef0b5e09637eb96e085b"
    )
    x = pd.read_csv(path, index_col="gene")
    out = []
    for m in ["direct", "conditional", "separate"]:
        block = x[[f"fold{i}-{m}" for i in range(3)]].reindex(GENES)
        shift = block.abs().mean(1)
        scale = np.sqrt((shift**2).mean())
        assert scale > 0
        w = (shift / scale).clip(0.25, 4).fillna(1.0)
        for gene in GENES:
            out.append((gene, m, shift[gene], scale, w[gene]))
    return pd.DataFrame(
        out, columns=["gene", "method", "absolute_change", "rms", "weight"]
    )


def audit(folder, write):
    first = pd.read_csv(checked(folder, "BPdata.txt"), sep="\t", usecols=["NATION"])
    z = load(folder)
    v = (
        pd.concat(
            [t.NATION.value_counts().rename(n) for t, n in [(first, "v1"), (z, "v2")]],
            axis=1,
        )
        .rename_axis("site")
        .reset_index()
    )
    assert int(v.v1.sum()) == 208
    out = pd.DataFrame(tables(z))
    article = publication(z, folder)
    save("releases.csv", v, write)
    save("groups.csv", pd.DataFrame(basic(z)), write)
    save("coding.csv", out, write)
    save("table2.csv", article, write)
    save("weights.csv", response_weights(), write)
    print(out[out["sample"] == "both"].round(4).to_string(index=False))
    print("Maximum percentage point disagreement per gene")
    print(article.groupby("gene").abs_difference_pp.max().round(3))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    audit(args.cache, args.write)
