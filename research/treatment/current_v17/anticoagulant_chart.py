"""Render trial-level contrasts on a shared absolute scale, without pooling trials."""

import argparse
import csv
import html

from anticoagulant import HERE, OUT

OUTPUT = HERE.parents[2] / "docs/hip-reports.svg"


def fmt(x):
    return f"{x:+.2f}".replace("-", "−")


def chart():
    with (OUT / "differences.csv").open() as f:
        groups = [
            v
            for v in csv.DictReader(f)
            if v["label"] == "hip" and v["group"] in ("combined", "treated")
        ]
    with (OUT / "groups.csv").open() as f:
        raw = list(csv.DictReader(f))
    if len(groups) != 4 or len({q["trial"] for q in groups}) != 4 or len(raw) != 10:
        raise ValueError("Different groups")

    def x(z):
        return 212 + 60 * z

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t d" width="636" height="708" viewBox="0 0 424 472" font-family="Arial, Liberation Sans, sans-serif">',
        '<title id="t">Serious hip fracture reports</title>',
        '<desc id="d">Differences per 1,000 people compared with warfarin. All four 95% intervals span zero. '
        + html.escape(
            " ".join(
                f"{v['drug']} {fmt(float(v['difference_per_1000']))}." for v in groups
            )
        )
        + "</desc>",
        '<rect width="424" height="472" rx="11" fill="#f3f8f7"/>',
    ]

    def label(x, y, v, size=16, b=False, align="start", color="#153f47"):
        parts.append(
            f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{align}" font-size="{size}" font-weight="{700 if b else 400}">{html.escape(v)}</text>'
        )

    def line(x, y, x1, y1, w, c):
        parts.append(
            f'<line x1="{x:.2f}" y1="{y}" x2="{x1:.2f}" y2="{y1}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
        )

    label(16, 32, "Serious hip fracture reports", 22, True)
    label(16, 58, "Compared with warfarin in each trial", 17)
    label(16, 84, "Fewer per 1,000", 15, True)
    label(408, 84, "More per 1,000", 15, True, "end")
    for i in [-3, -2, -1, 0, 1, 2, 3]:
        label(
            x(i),
            108,
            str(i).replace("-", "−") if i <= 0 else "+" + str(i),
            15,
            i == 0,
            "middle",
        )
    line(x(-3), 118, x(3), 118, 1, "#a1b9b6")
    for j, g in enumerate(groups):
        k = g["trial"]
        d, lo, hi = [float(g[h]) for h in ["difference_per_1000", "low", "high"]]
        if not -3 < lo < 0 < hi < 3 or not lo < d < hi:
            raise ValueError("Chart out of bounds")
        for control in [True, False]:
            rows = [
                a
                for a in raw
                if a["trial"] == k and (a["group"] == "control") == control
            ]
            key = "warfarin" if control else "treated"
            if sum(int(a["hip"]) for a in rows) != int(g[key]) or sum(
                int(a["at_risk"]) for a in rows
            ) != int(g[key + "_n"]):
                raise ValueError("Wrong assignment")
        top = 142 + 62 * j
        shade = "#09665b" if j == 0 else "#3a6385"
        label(16, top, g["drug"], 17, True)
        label(
            408,
            top,
            fmt(d) + "  (" + fmt(lo) + " to " + fmt(hi) + ")",
            15,
            False,
            "end",
        )
        y = top + 21
        for i in [-3, -2, -1, 0, 1, 2, 3]:
            line(
                x(i),
                y - 11,
                x(i),
                y + 11,
                1.75 if i == 0 else 1,
                "#153f47" if i == 0 else "#c7dcd9",
            )
        line(x(lo), y, x(hi), y, 3, shade)
        for z in [lo, hi]:
            line(x(z), y - 5, x(z), y + 5, 2, shade)
        parts.append(
            f'<circle cx="{x(d):.2f}" cy="{y}" r="6" fill="{shade}" stroke="white" stroke-width="1.3"/>'
        )
    line(16, 374, 408, 374, 1, "#adcac4")
    label(16, 400, "Every 95% interval crosses zero.", 18, True)
    label(16, 426, "We can’t tell if any drug prevented hip", 17)
    label(16, 448, "fractures. Follow-up varied across trials.", 17)
    return "\n".join([*parts, "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    if p.parse_args().check:
        if OUTPUT.read_text() != chart():
            raise ValueError("Chart changed")
    else:
        OUTPUT.write_text(chart())
