"""Build an accessible fixed-budget chart from the checked selection counts."""

import argparse
import html
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def render(title, sub, units, rows, n, note):
    if len(rows) != 5 or not all(0 <= value <= n for _, value, _ in rows):
        raise ValueError("Unexpected comparison")
    alt = (
        ". ".join(f"{label} {count} of {n}" for label, count, _ in rows)
        + ". "
        + note[0]
        + " "
        + note[1]
    )
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t d" viewBox="0 0 456 366" width="730" height="586" font-family="Arial, Liberation Sans, sans-serif">',
        f'<title id="t">{html.escape(title)}</title><desc id="d">{html.escape(alt)}</desc>',
        '<rect width="456" height="366" rx="14" fill="#F3F8F7"/>',
    ]

    def text(x, y, s, size=16, weight=400, fill="#123F48", anchor="start"):
        pieces.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" font-size="{size}" font-weight="{weight}">{html.escape(str(s))}</text>'
        )

    text(18, 32, title, 22, 700)
    text(18, 57, sub)
    text(18, 91, "Method", 15, 700, "#355B60")
    text(438, 91, units, 15, 700, "#355B60", "end")
    for row, (label, count, primary) in enumerate(rows):
        y = 119 + 37 * row
        if primary:
            pieces.append(
                f'<rect x="9" y="{y - 20}" width="438" height="31" fill="#DCECE9" rx="6"/>'
            )
        color = "#08645C" if primary else "#496B87"
        text(18, y + 1, label, 16, 700 if primary else 400)
        for i in range(n):
            x = 222 + i * 157 / n
            ink = color if i < count else "#CADAD8" if not primary else "#B3CECB"
            pieces.append(
                f'<rect x="{x:.2f}" y="{y - 13}" width="{157 / n - 2:.2f}" height="15" rx="1.7" fill="{ink}"/>'
            )
        text(438, y + 1, f"{count} / {n}", 16, 700, color, "end")
    pieces.append('<path d="M18 291H438" stroke="#B3CFCA"/>')
    text(18, 319, note[0], 16, 700)
    text(18, 343, note[1])
    return ("\n".join(pieces) + "\n</svg>\n").encode()


FILE = "osteoblasts.svg"


def chart():
    z = pd.read_csv(HERE / "within/summary.csv")
    q = z[z.fraction == 1].set_index("rule", verify_integrity=True)
    details = pd.read_csv(HERE / "within/results.csv.gz")
    trial = [
        ("All inputs ridge", "All inputs regression"),
        ("Average of 6 lab scores", "Average of 6 lab scores"),
        ("Mixture / ParticleGAN", "ParticleGAN search"),
        ("Mixture / Starting winner", "Best starting rule"),
        ("RNA ridge", "RNA regression"),
    ]
    bars = []
    for k, label in trial:
        r = details[(details.rule == k) & (details.fraction == 1)]
        if not r.key.is_unique or len(r) != 20 or r.warn.sum() != q.loc[k, "found"]:
            raise ValueError("Changed selections")
        bars.append((label, int(r.warn.sum()), k == "Mixture / ParticleGAN"))
    return render(
        "Which test caught more warnings?",
        "48 of 1,139 compounds lowered the activity reading.",
        "Warnings in 20 checks",
        bars,
        20,
        [
            "Random picks would catch about one warning.",
            "A low reading calls for a closer look at cell health.",
        ],
    )


def main(check):
    file = HERE.parents[2] / "docs" / FILE
    svg = chart()
    if check:
        if file.read_bytes() != svg:
            raise ValueError("Chart changed")
    else:
        file.write_bytes(svg)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    main(p.parse_args().check)
