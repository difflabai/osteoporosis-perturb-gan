"""Check the source table before generating a small figure for the detailed report."""

import csv
import hashlib
import json
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

HERE = Path(__file__).resolve().parent
P = HERE / "blood_pressure"
TITLE = "A difference on stairs, unclear for walking"


def data():
    tasks = P / "mobility_tasks.csv"
    table = P / "background_checks.csv"
    proof = json.loads((P / "mobility.json").read_text())
    if (
        hashlib.sha256(tasks.read_bytes()).hexdigest()
        != proof["files"]["blood_pressure/mobility_tasks.csv"]
    ):
        raise ValueError("Mobility checks changed")
    lock = P / "background.json"
    if (
        hashlib.sha256(lock.read_bytes()).hexdigest()
        != proof["files"]["blood_pressure/background.json"]
    ):
        raise ValueError("Changed original checks")
    if (
        hashlib.sha256(table.read_bytes()).hexdigest()
        != json.loads(lock.read_bytes())["files"][
            "current_v17/blood_pressure/background_checks.csv"
        ]
    ):
        raise ValueError("Changed original comparison")
    with tasks.open(newline="", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    with table.open(newline="", encoding="utf8") as f:
        rows.extend(
            dict(task="stairs", **r)
            for r in csv.DictReader(f)
            if r["survey"] == "follow_up"
            and r["first"] == "amlodipine"
            and r["second"] == "valsartan"
            and r["check"] == "stairs"
        )
    return rows


def results(rows):
    for key, name in [
        ("stairs", "Climbing ten steps"),
        ("three_blocks", "Walking three blocks"),
        ("mile", "Walking a mile"),
        ("standing", "Standing for 20 minutes"),
    ]:
        group = [r for r in rows if r["task"] == key]
        if len(group) != 1 or group[0]["decision"] != "comparable":
            raise ValueError("Unexpected outcome")
        point, lo, hi = [float(group[0][k]) for k in ("difference", "low", "high")]
        if not -9.5 <= lo <= point <= hi <= 13.5:
            raise ValueError("Recheck mobility scale")
        yield name, point, lo, hi


def render():
    rows = list(results(data()))
    if not (rows[0][2] > 0 and all(lo < 0 < hi for _, _, lo, hi in rows[1:])):
        raise ValueError("Review summary")
    desc = (
        "New reports of difficulty per 100 people on amlodipine minus valsartan with 95% intervals. "
        + ". ".join(f"{k} {v:.2f} ({lo:.2f} to {hi:.2f})" for k, v, lo, hi in rows)
        + "."
    )
    c = Canvas(526, TITLE, desc)
    c.text(22, 33, "Mobility    /    Adults aged 65 and older", 19, 700, TEAL)
    c.text(22, 72, "Who reported new difficulty?", 27, 700, INK)
    c.text(22, 102, "Per 100 on amlodipine compared with valsartan", 19, 400, GRAY)

    def x(value):
        return 224 + 20 * value

    for j, (label, v, lo, hi) in enumerate(rows):
        y = 145 + 75 * j
        color = OCHRE if not j else GRAY
        c.text(22, y, label, 21, 700, INK)
        c.text(478, y, f"{v:+.1f}".replace("-", "−"), 22, 700, color, True)
        c.parts.append(
            f'<path d="M224 {y + 9}v41" stroke="#8294a0" stroke-width="2" stroke-dasharray="5 4"/><path d="M{x(lo):.2f} {y + 29}H{x(hi):.2f}" stroke="{color}" stroke-width="5" stroke-linecap="round"/><circle cx="{x(v):.2f}" cy="{y + 29}" r="9" fill="{color}" stroke="white" stroke-width="2"/>'
        )
    c.rule(424)
    for tick in (-9, -6, -3, 0, 3, 6, 9, 12):
        c.text(
            x(tick),
            448,
            str(tick).replace("-", "−"),
            18,
            700 if tick == 0 else 400,
            GRAY,
            True,
        )
    c.text(22, 480, "Lines show 95% intervals. Zero means no gap.", 19, 400, GRAY)
    c.text(22, 507, "Only the stair comparison was clear.", 19, 700, OCHRE)
    return c.finish()
