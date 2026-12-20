"""Explicit parsing of the registry numbers and counterion spellings in S1."""

import argparse
import re
from pathlib import Path

import requests

import osteoblast_lookups as l

SUFFIX = {
    "HCl": "hydrochloride",
    "2HCl": "dihydrochloride",
    "Na": "sodium",
    "Br": "bromide",
    "2Br": "dibromide",
    "HCl·H2O": "hydrochloride monohydrate",
    "HCl·2H2O": "hydrochloride dihydrate",
    "2Na·5H2O": "disodium pentahydrate",
}


def checks(cas):
    if not re.fullmatch(r"\d{2,7}-\d\d-\d", cas):
        return False
    d = cas.replace("-", "")
    return sum((j + 1) * int(v) for j, v in enumerate(d[:-1][::-1])) % 10 == int(d[-1])


def variants(q):
    if "|" in q:
        name, cas = q.split("|")
        if not checks(cas):
            return {}
        return {"name": name, "cas": cas}
    if "·" in q:
        base, form = q.split("·", 1)
        if form not in SUFFIX:
            raise ValueError("Unknown suffix")
        return {"expanded": base + " " + SUFFIX[form], "base": base}
    return {}


def collect(folder):
    v = l.extract(l.sheet(folder))
    queries = sorted({a for q in v["query"] for a in variants(q).values()})
    with requests.Session() as sess:
        for i, q in enumerate(queries):
            l.fetch(sess, folder, q)
            if i % 20 == 0:
                print(i, len(queries), flush=True)
    if any(not l.path(folder, q).is_file() for q in queries):
        raise ValueError("Unresolved name query")
    print("done", len(queries), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(p.parse_args().folder)
