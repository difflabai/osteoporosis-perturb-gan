"""Check the UK comparator and inspect new RESULT-Hip registry outputs."""

import argparse
import hashlib
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from study import save

REGISTRY = "https://www.isrctn.com/api/trial/28818784/format/default"
PROTOCOL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13677165.1/PMC13677165.1.xml"


def xml(cache, name, url):
    if cache:
        data = (cache / name).read_bytes()
    else:
        response = requests.get(url, timeout=40)
        response.raise_for_status()
        data = response.content
    return data


def verify(cache, write):
    reg = BeautifulSoup(xml(cache, "registry", REGISTRY), "xml")
    if reg.trial.get("publicIdentifierCanonical") != "ISRCTN28818784":
        raise ValueError("Unexpected trial identifier")
    protocol = xml(cache, "PMC13677165.1.xml", PROTOCOL)
    if (
        hashlib.sha256(protocol).hexdigest()
        != "b0feaedb3c87c7979801eeadcd53db0ad3bd3f34a5b492e79740c8c79dac149c"
    ):
        raise ValueError("UK protocol changed")
    d = BeautifulSoup(protocol, "xml")
    text = " ".join(d.get_text(" ", strip=True).split())
    if (
        "we estimated 30-day all-cause mortality to be 7%" not in text
        or "protocol" not in d.find("title-group").get_text(" ", strip=True).lower()
    ):
        raise ValueError("UK planning assumption changed")
    ident = "32703548"
    u = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={ident}&retmode=xml"
    pilot = BeautifulSoup(xml(cache, f"{ident}.xml", u), "xml")
    summary = " ".join(
        x.get_text(" ", strip=True) for x in pilot.find_all("AbstractText")
    )
    for fragment in [
        "We enrolled 200 (22%) of 907",
        "62 (31%)",
        "58% of patients in the restrictive group received no transfusion compared with 4% in the liberal group",
        "14/26",
        "24/34",
    ]:
        if fragment not in summary:
            raise ValueError("Feasibility study values changed")
    # Investigators' flow diagram places 26 of the 62 exposed participants in liberal care.
    n = [26, 62 - 26]
    received = []
    for size, percent_zero in zip(n, [4, 58], strict=True):
        (zero,) = [
            k for k in range(size + 1) if abs(100 * k / size - percent_zero) < 0.5
        ]
        received.append([size - zero, size])
    save(
        "uk_reference",
        {
            "planned_mortality": 0.07,
            "feasibility_received": received,
            "feasibility_troponin": [[14, 26], [24, 34]],
        },
        write,
    )
    outputs = [
        (o.get("outputType"), o.externalLink.get("url") if o.externalLink else None)
        for o in reg.find_all("output")
        if "result" in o.get("outputType", "").lower()
    ]
    print(
        "Registry updated",
        reg.trial["lastUpdated"],
        "listed results-type outputs:",
        outputs,
    )
    if outputs == [("resultsarticle", "https://pubmed.ncbi.nlm.nih.gov/42893795/")]:
        print(
            "The linked publication is the protocol. No randomized arm counts in these outputs."
        )
    else:
        print("Review the current registry outputs for compatible arm-level data.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    verify(a.cache, a.write)
