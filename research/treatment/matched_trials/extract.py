"""Verify public sponsor tables against posted trial measures and safety groups."""

from __future__ import annotations

import hashlib
import html
import re
import subprocess

from analysis_core import participants, registry, write

# Sponsor study code, PDF hash, registry hash, table numbers and PDF page positions.
# The PDF page index differs from printed numbering. Inspect the full population.
TRIALS = {
    "NCT00348309": (
        "AVA102672",
        "9016145b8bfed50047a6dfd6e48abf09150f5debcb261f21044620bda2decc6a",
        "68a7b840d2cd8d40006fe6aba0997f2a08e500acdf5bea1fed8598bfd7d910a3",
        48,
        "8.46",
        3854,
        [857, 770, 827],
        [3, 1, 2],
    ),
    "NCT00348140": (
        "AVA102670",
        "9e1a68cca121d33db486e769e18366c955f556457c1ad8e8e57667889bfb8a46",
        "424311317656a96db2335a54610af6f8630fd33e95319cd744a0b73411046592",
        48,
        "8.49",
        4072,
        [804, 718, 774],
        [10, 3, 6],
    ),
    "NCT00428090": (
        "105640",
        "6edd7e52074cefdece3d00b180d2dea23202888e3b262c2c89f429b603fb4e24",
        "9c65c828d788c2c7312bcbdd966b8635c84813e8076277dcb5fe3f2b46b66424",
        24,
        "8.47",
        3036,
        [643, 573, 621],
        [10, 3, 6],
    ),
}
LEVELS = ("placebo", "2 mg", "8 mg", "donepezil")


def download(url):
    result = subprocess.run(
        [
            "curl",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--location",
            "--fail",
            "--silent",
            "--show-error",
            "--retry",
            "2",
            "--max-time",
            "210",
            url,
        ],
        check=True,
        capture_output=True,
    )
    return result.stdout


def report(cache, code, digest, number):
    path = cache / (code + ".0.pdf")
    if not path.exists():
        page = "https://www.gsk-studyregister.com/trials/" + code
        text = html.unescape(html.unescape(download(page).decode()))
        if number not in text:
            raise ValueError(f"Check sponsor page {page}")
        urls = {
            u
            for u in re.findall(r'href="([^"]+)"', text)
            if u.startswith(
                "https://filehosting-v2.pharmacm.com/api/Attachment/Download?"
            )
            and "parentIdentifier=" + code + "&" in u
            and "clinical-study-report" in u
            and ".pdf" in u
        }
        (url,) = urls
        data = download(url)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Check updated report and table numbers")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check {code}")
    return path


def page(pdf, i):
    raw = subprocess.run(
        ["pdftotext", "-layout", "-f", str(i), "-l", str(i), str(pdf), "-"],
        capture_output=True,
        check=True,
    ).stdout
    return " ".join(raw.decode().replace("−", "-").split())


def by_arm(groups):
    labels = [g["title"].lower().replace(" ", "") for g in groups]
    assert len(groups) in (3, 4) and labels[0] == "placebo"
    for i, strength in [(1, "2mg"), (2, "8mg")]:
        assert strength in labels[i] and (
            "rsg" in labels[i] or "rosiglitazone" in labels[i]
        )
    if len(groups) == 4:
        assert "donepezil" in labels[3]
    return [g["id"] for g in groups]


def fracture_rows(pdf, t, tab, position, flow):
    data = page(pdf, position)
    if not (
        "Table " + tab in data
        and "Population: Safety" in data
        and "Cohort: Full population Phase: TREATMENT" in data
        and "Placebo 2mg RSG XR 8mg RSG XR" in data
    ):
        raise ValueError("Check the full population and treatment period")
    denoms = list(map(int, re.findall(r"\(N=(\d+)\)", data)))

    def counts(before, after):
        chunk = data.split(before, 1)[1].split(after, 1)[0]
        return list(map(int, re.sub(r"\([^)]*\)", "", chunk).split()))

    events = counts("Any event", "Hip")
    hip = counts("Hip", "Other" if len(flow) == 3 else "Upper arm")
    for counts_row in (denoms, events, hip):
        assert (
            len(counts_row) == len(flow) + 1 and sum(counts_row[:-1]) == counts_row[-1]
        )
    for i, r in enumerate(flow):
        assert denoms[i] == r["serious_n"] and 0 <= hip[i] <= events[i] <= denoms[i]
        yield {
            "trial": t,
            "strength": LEVELS[i],
            "people": denoms[i],
            "any_fracture": events[i],
            "hip": hip[i],
            "table": tab,
            "pdf_page": position,
        }


def extract(cache):
    people = []
    measures = []
    for t, (
        code,
        pdf_sha,
        reg_sha,
        weeks,
        tab,
        fracture_page,
        pages,
        ordinals,
    ) in TRIALS.items():
        doc = registry(cache, t, reg_sha)
        pdf = report(cache, code, pdf_sha, t)
        flow = list(participants(t, doc))
        assert [g["group"] for g in flow] == by_arm(
            doc["adverseEventsModule"]["eventGroups"]
        )
        people.extend(flow)
        measures.extend(fracture_rows(pdf, t, tab, fracture_page, flow))
    write("participants.csv", people)
    write("form.csv", measures)


def safety(cache):
    subjects = []
    coverage = []
    for t, (_, _, digest, _, _, _, _, _) in TRIALS.items():
        section = registry(cache, t, digest)["adverseEventsModule"]
        group_ids = by_arm(section["eventGroups"])
        for family, pattern in (
            ("fractures", r"fractur"),
            ("falls", r"\bfall(s)?\b"),
            ("swelling", r"^oedema peripheral$"),
        ):
            for seriousness, field in (
                ("serious", "seriousEvents"),
                ("other", "otherEvents"),
            ):
                terms = [
                    r
                    for r in section.get(field, [])
                    if re.search(pattern, r["term"], re.IGNORECASE)
                ]
                for j, g in enumerate(group_ids):
                    counts_for_term = []
                    ns = set()
                    info = {
                        "trial": t,
                        "family": family,
                        "category": seriousness,
                        "strength": LEVELS[j],
                    }
                    for r in terms:
                        (data,) = [s for s in r["stats"] if s["groupId"] == g]
                        n = data["numAtRisk"]
                        count = data["numAffected"]
                        assert 0 <= count <= n
                        counts_for_term.append(count)
                        ns.add(n)
                        subjects.append(
                            dict(**info, term=r["term"], people=count, at_risk=n)
                        )
                    if terms:
                        (n,) = ns
                        low = max(counts_for_term)
                        high = min(sum(counts_for_term), n)
                    else:
                        n = low = high = ""
                    coverage.append(
                        dict(
                            **info,
                            terms=len(terms),
                            at_risk=n,
                            minimum=low,
                            maximum=high,
                        )
                    )
    write("terms.csv", subjects)
    write("bounds.csv", coverage)
    return coverage
