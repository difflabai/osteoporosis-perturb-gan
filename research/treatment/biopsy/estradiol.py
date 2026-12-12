"""Freeze estradiol forecasts from other families. No biopsy data or held RNA."""

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CORE = Path(os.environ["LUNG"]) / "research/treatment/mechanisms"
sys.path.insert(0, str(CORE))

from enrol import CELL, PROJECTS, loaded, place, save
from forecast import (
    FP,
    FULL,
    MEAN,
    THREE,
    chemical,
    kernels,
    language,
    predict,
    regression,
)
from represent import (
    STATES,
    entries,
    environment,
    load_model,
    pack,
    tensor_digest,
    unpack,
    vectors,
)
from responses import average, raw

KEY = "CHEMBL135"
FAMILY = "CHEMBL1201151"
EXACT = "VOXZDWNPVJITMN-ZBRFXRBCSA-N"


def source():
    a, b = [loaded(k) for k in ("copd", "alz")]

    def row(t):
        return t.loc[t.key == KEY].reset_index(drop=True)

    s = row(a)
    pd.testing.assert_frame_equal(s, row(b))
    if (
        len(s) != 1
        or s.loc[0, "family"] != FAMILY
        or s.loc[0, "test"]
        or not s.loc[0, "prior_tau"]
        or s.loc[0, "inchikey"] != EXACT
        or s.loc[0, "um"] != "10"
        or (loaded("osteo").key == KEY).any()
    ):
        raise ValueError("Unexpected exposure")
    return s


def prompt(single, device, generate, write, prepare):
    seq = list(entries("osteo", single))
    frame = pd.DataFrame([r for r, v in seq])
    home = place("osteo")
    old = pd.read_csv(home / "prompts.csv", keep_default_na=False)
    pd.testing.assert_frame_equal(
        frame[frame.key == "blank"].reset_index(drop=True),
        old[old.key == "blank"].reset_index(drop=True),
    )
    if len(frame) != 4 or set(frame.state) != set(STATES):
        raise ValueError("Expected four prompts")
    save(HERE / "estradiol_context.csv", frame, write)
    if prepare:
        return {}
    p = HERE / "estradiol_states.npz"
    if generate:
        net = load_model(device)
        save(HERE / "estradiol_environment.json", environment(net, device), write)
        v = np.stack([z for _, z in vectors(seq, net, device, "estradiol")])
        pack(p, {"bits": v, "hashes": frame["hash"].to_numpy(dtype=str)}, write)
    with np.load(p, allow_pickle=False) as a:
        np.testing.assert_array_equal(a["hashes"], frame["hash"].to_numpy())
        bits = a["bits"]
    x = unpack(bits).astype(float)
    if x.shape != (4, 2, 2560) or not np.isfinite(x).all():
        raise ValueError("Unexpected values")
    result = {}
    with np.load(home / "states.npz", allow_pickle=False) as a:
        if a["keys"][0] != "blank":
            raise ValueError("Missing blank")
        for k in STATES:
            i, j = frame.index[frame.state.eq(k)]
            if frame.loc[i, "key"] != "blank" or frame.loc[j, "key"] != KEY:
                raise ValueError("Wrong order")
            np.testing.assert_array_equal(a[k][0], bits[i, 1])
            result[k] = x[[j], 1] - x[[i], 1]
            if k == "separate":
                np.testing.assert_array_equal(a["prefix"][0], bits[i, 0])
                result["prefix"] = x[[j], 0] - x[[i], 0]
    return result


def extra(single):
    keep = None
    for d in ("copd", "alz"):
        t = loaded(d)
        j = np.flatnonzero(t.key == KEY)
        if len(j) != len(single):
            raise ValueError("Unexpected parent")
        z = {
            k: np.take(x, j, axis=1 if k == "assay" else 0)
            for k, x in chemical(d, t).items()
        }
        if keep is not None:
            for name, value in z.items():
                np.testing.assert_allclose(value, keep[name], atol=1e-6, rtol=1e-5)
        else:
            keep = z
    return keep


def insert(t, data, single, observations):
    if KEY in set(t.key) or set(single.key) != {KEY} or set(data) != set(observations):
        raise ValueError("Ambiguous extension")
    combined = pd.concat([t, single], ignore_index=True)
    z = combined.key.argsort(kind="stable").to_numpy()
    if not combined.key.is_unique:
        raise ValueError("Repeated structure")
    matrices = {}
    for name, x in data.items():
        axis = 1 if name == "assay" else 0
        if x.shape[axis] != len(t) or observations[name].shape[axis] != 1:
            raise ValueError("Wrong representation order")
        joined = np.concatenate([x, observations[name]], axis=axis)
        matrices[name] = np.take(joined, z, axis=axis)
    return combined.iloc[z].reset_index(drop=True), matrices


def assignment(t):
    train = np.flatnonzero(~t.test & t.family.ne(FAMILY))
    query = np.flatnonzero(t.key.eq(KEY))
    if (
        len(query) != 1
        or t.iloc[query[0]].family != FAMILY
        or not t.key.is_monotonic_increasing
        or set(t.iloc[train].family) & set(t.iloc[query].family)
        or not t.key.is_unique
    ):
        raise ValueError("Family or parent overlap")
    return train, query


def fitmeans(data, t, train, y):
    k = kernels(data, t, train)
    center = y.mean(0)
    knn = np.argsort(-k[FP][np.ix_(train, train)], axis=1, kind="stable")[:, :3]
    result = {MEAN: center, THREE: y[knn].mean(axis=1).mean(axis=0)}
    for name, K in k.items():
        result[name] = regression(K, train, train, y).mean(0)
    return result


def run(args):
    single = source()
    special = extra(single)
    special.update(prompt(single, args.device, args.forward, args.write, args.prepare))
    inputs, values = raw(False)
    rows = []
    predictions = {"gene": values.columns.to_numpy()}
    for d in PROJECTS:
        cell = CELL[d]
        phase = inputs[d]
        if phase.test.any() or set(phase.use) != {"target"}:
            raise ValueError("Reserved labels")
        t = loaded(d)
        data = chemical(d, t)
        if not args.prepare:
            data.update(language(d, t))
        if d == "osteo":
            t, data = insert(t, data, single, special)
        train, query = assignment(t)
        obs = average(values, phase, t.key, "target")
        x = obs[query[0]]
        if (d == "osteo" and not np.isnan(x).all()) or (
            d != "osteo" and not np.isfinite(x).all()
        ):
            raise ValueError("Check available estradiol observations")
        if not np.isfinite(obs[train]).all():
            raise ValueError("Missing training labels")
        y = obs[train]
        linked = predict(data, t, train, query, y)
        print(cell, len(train), t.iloc[train].family.nunique(), len(linked), flush=True)
        if args.prepare:
            continue
        means = fitmeans(data, t, train, y)
        if set(linked) != set(FULL) or set(linked) != set(means):
            raise ValueError("Comparison missing")
        if d != "osteo":
            linked["Observed"] = x[None, :]
            means["Observed"] = y.mean(0)
        predictions[cell + "|response_mean"] = y.mean(0)
        for name, v in linked.items():
            label = cell + "|" + name
            predictions[label + "|full"] = v[0]
            predictions[label + "|fit_mean"] = means[name]
            rows.append(
                {
                    "cell": cell,
                    "method": name,
                    "train": len(train),
                    "families": t.iloc[train].family.nunique(),
                    "family_removed": int(t.family.eq(FAMILY).sum()),
                    "assay_preexposed": True,
                    "training_hash": tensor_digest(y),
                    "forecast_hash": tensor_digest(v[0]),
                }
            )
    if not args.prepare:
        save(HERE / "transfer_fits.csv", pd.DataFrame(rows), args.write)
        save(HERE / "transfer.csv.gz", pd.DataFrame(predictions), args.write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--forward", action="store_true")
    group.add_argument("--prepare", action="store_true")
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--device", default="cuda:0")
    run(cli.parse_args())
