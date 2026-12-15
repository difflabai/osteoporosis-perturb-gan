"""The first ParticleGAN shortlist and a separate fracture trial."""

from charts import ACCENT, BLUE, MUTED, PALE, SLATE, Chart, bars, box, read, text


def people():
    source = "human_use/spine_risk.csv"
    values = []
    trial = read(source)
    if [r["arm"] for r in trial] != ["Minodronate", "Placebo"] or any(
        r["months"] != "24" or r["endpoint"] != "New radiographic vertebral fracture"
        for r in trial
    ):
        raise ValueError("Expected one two-year risk estimate per arm")
    for row in trial:
        value = float(row["risk_percent"])
        values.append((row["arm"], value, f"{value:.1f}%", row["arm"] == "Minodronate"))
    return bars(
        "Risk of a new spinal fracture",
        "Two-year estimates from spine imaging in Japan",
        source,
        ("Trial group", "Estimated risk"),
        values,
        maximum=25,
        label_width=151,
        footnote="704 women enrolled, all with a prior spinal fracture.",
    )


def candidates():
    source = "feedback/within/picks.csv"
    picks = [r for r in read(source) if r["method"] == "Game settings within assay"]
    # Put the two choices unique to this list first. Keep all five, including the miss.
    order = ["RG-108", "DMOG", "Daminozide", "CBHA", "C646"]
    picks.sort(key=lambda r: order.index(r["compound"]))
    if [r["compound"] for r in picks] != order:
        raise ValueError("First ParticleGAN list changed")
    marks = [
        text(24, 107, "Compound", size=17, weight=600, fill=MUTED),
        text(174, 107, "Bone marker", size=17, weight=600, fill=MUTED),
        text(358, 107, "Cell activity", size=17, weight=600, fill=MUTED),
        text(174, 131, "Goal ≥100%", size=17, fill=ACCENT),
        text(358, 131, "Goal ≥80%", size=17, fill=ACCENT),
    ]
    rows = []
    for i, row in enumerate(picks):
        marker = 100 * float(row["alp"])
        activity = 100 * min(float(row["mts0"]), float(row["mts14"]))
        passed = marker >= 100 and activity >= 80
        if row["outcome"] != ("pass" if passed else "fail"):
            raise ValueError(f"Unexpected outcome for {row['compound']}")
        y = 166 + 43 * i
        marks.append(text(24, y + 6, row["compound"], weight=600, size=18))
        for x, value, goal in ((174, marker, 100), (358, activity, 80)):
            if not 0 <= value <= 170:
                raise ValueError("Value outside the plotted range")
            marks.extend(
                [
                    box(x, y - 8, 93.5, 16, PALE),
                    box(x, y - 8, 0.55 * value, 16, BLUE if value >= goal else SLATE),
                    box(x + 0.55 * goal - 1, y - 12, 2, 24, ACCENT),
                    text(
                        x + 157,
                        y + 6,
                        f"{value:.0f}%",
                        size=18,
                        weight=700,
                        anchor="end",
                    ),
                ]
            )
        rows.append((row["compound"], f"{marker:.0f}%", f"{activity:.0f}%"))
    marks.extend(
        [
            box(24, 369, 492, 1, PALE),
            text(
                24,
                399,
                "Day 14 marker and the lower of two activity readings.",
                size=17.5,
                fill=MUTED,
            ),
        ]
    )
    return Chart(
        "Five ParticleGAN picks in human cells",
        "Untreated cells set the reference at 100%.",
        ("Compound", "Bone marker", "Cell activity"),
        rows,
        marks,
        421,
        source,
    )
