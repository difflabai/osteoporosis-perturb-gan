"""Compare matched CellGemma residuals on observed and generated donor contrasts."""

import argparse
import json
import sys

import pandas as pd
import torch

from diagnose import report, weights
from v17 import HERE, configuration

sys.path.insert(0, str(HERE.parent))
from generate import batches, snapshot
from score import compare, decode, decoder, identify, unit
from targets import references

ORIGIN = HERE.parent / "exposure"
EXTENDED = HERE.parent / "length"


def references_for(profile, directions):
    saved, _ = references()
    return {**saved, **weights(directions)}


def decision(frame, matches):
    assert len(frame) == 48 and len(matches) == 36
    rows = []
    full = []
    for method in ("network", "empirical", "v17"):
        paired, table = compare(frame, ["paired", "independent", method])
        assert table.batches.eq(6).all()
        table["passes"] = table.positive_all.eq(6) & table.above_gap_all.ge(4)
        table["all_controls"] = (
            table.set_index("exposure")
            .loc[["zoledronic acid@0.173", "raloxifene@0.029"], "passes"]
            .all()
        )
        rows.append(
            table.rename(columns={"delta_" + method: "delta_method"}).assign(
                method=method
            )
        )
        full.append(
            paired.rename(
                columns={
                    "delta_" + method: "delta_method",
                    "blank_gap_" + method: "blank_gap_method",
                }
            ).assign(method=method)
        )
    summary = pd.concat(rows, ignore_index=True)
    repeat = matches.groupby("exposure", as_index=False)[
        ["correct", "same_molecule"]
    ].sum()
    return {
        "drug_pairs": pd.concat(full, ignore_index=True),
        "decision": summary.merge(repeat, on="exposure", validate="many_to_one"),
    }


@torch.inference_mode()
def compute(cap):
    configuration()
    torch.set_num_threads(1)
    sd = snapshot()
    net = decoder(sd)
    directions = pd.read_csv(HERE / "directions.csv")
    folder = ORIGIN if cap == 320 else EXTENDED
    rows = []
    matrices = {}
    files = set()
    loaded = {}
    for filename, cfg, _, baseline in batches(ORIGIN, sd, cap=cap):
        path = folder / "draws" / filename
        assert path not in files
        files.add(path)
        batch = json.loads(path.read_text())
        assert batch["config"] == cfg and len(set(cfg["keys"])) == len(cfg["keys"])
        profile, seed = cfg["profile"], cfg["seed"]
        vecs = matrices.setdefault(profile, {}).setdefault(seed, {})
        if profile not in loaded:
            basis = references_for(profile, directions)
            loaded[profile] = (
                baseline.index,
                {
                    name: -unit(ref.reindex(baseline.index).fillna(0).to_numpy())
                    for name, ref in basis.items()
                },
            )
        genes, refs = loaded[profile]
        assert genes.equals(baseline.index)
        for key, draw in zip(cfg["keys"], batch["rows"], strict=True):
            assert 0 <= draw["tokens"] <= cap and draw["truncated"] == (
                draw["tokens"] == cap
            )
            x, n, k = decode(draw, baseline, net)
            if not k:
                raise ValueError(f"Undecodable {path.name} {key}")
            if key not in {"blank1", "blank2"}:
                vecs[key] = x
            rows.append(
                {
                    "profile": profile,
                    "seed": seed,
                    "exposure": key,
                    "tokens": draw["tokens"],
                    "capped": draw["truncated"],
                    "unique": k,
                    "recognized": n,
                    **{name: x @ w for name, w in refs.items()},
                }
            )
    assert files == set((folder / "draws").glob("*.json"))
    frame = pd.DataFrame(rows)
    matches = identify(matrices)
    matches["same_molecule"] = (
        matches.exposure.str.rsplit("@", n=1)
        .str[0]
        .eq(matches.closest.str.rsplit("@", n=1).str[0])
    )
    return {"drug_scores": frame, "retrieval": matches, **decision(frame, matches)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--long", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    tables = compute(8192 if args.long else 320)
    for key in ("decision", "guardrails"):
        if key in tables:
            print(tables[key].to_string(index=False))
    prefix = "long_" if args.long else ""
    report({prefix + k: v for k, v in tables.items()}, args.write)
