import csv
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.family"] = ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"]
rows = list(csv.DictReader(open(Path(__file__).with_name("results.csv"))))
ink = "#222D38"
blue = "#145C87"
orange = "#925E45"
for j, (name, metric) in enumerate(
    [("solve", "Solve pts"), ("time", "Time %"), ("cost", "Cost %")]
):
    fig = plt.figure(figsize=(10.8, 13.5))

    def label(x, y, s, n=24, color=ink, b=False, align="left"):
        fig.text(
            x,
            y,
            s,
            parse_math=False,
            size=n,
            color=color,
            ha=align,
            va="center",
            weight="bold" if b else "normal",
        )

    title = [
        "Superpowers shows no clear\ngain in solve rate",
        "Codex takes 92% longer\nwith Superpowers",
        "Superpowers raises estimated\ntoken costs by 87%",
    ][j]
    subtitle = [
        "Average solve rate across 42 coding issues",
        "Average minutes per attempt on 42 issues",
        "Average cost per attempt, including subagents",
    ][j]
    fig.text(
        0.07,
        0.96,
        title,
        va="top",
        size=35.7696,
        weight="bold",
        color="#333333",
        linespacing=1.15,
    )
    fig.text(0.07, 0.84830912, subtitle, va="top", size=23.328, color="#767676")
    fig.text(
        0.07,
        0.024,
        "Author: Dr. Randal S. Olson",
        va="bottom",
        size=17.1072,
        color="#767676",
    )
    fig.text(
        0.07,
        0.0537396,
        "Source: https://www.randalolson.com/2026/12/12/superpowers-plugin-coding-agent/",
        va="bottom",
        size=17.1072,
        color="#767676",
    )
    for k, m in enumerate(["All", "Luna", "Terra", "Sol", "Astra"]):
        r = next(
            r
            for r in rows
            if r["arm"] == "adapted" and r["model"] == m and r["metric"] == metric
        )
        a, b, v, lo, hi = [float(r[t]) for t in ["plain", "mean", "change", "lo", "hi"]]
        y = 0.765 - k * 0.134
        label(0.07, y, "All models" if not k else m, 26, ink, True)
        change = lambda n: f"{n:+.1f}" if not j else f"{n:+.0f}%"
        label(
            0.93,
            y,
            f"{change(v)}"
            + (" pts" if j == 0 else "")
            + f"  ({change(lo)} to {change(hi)})",
            21,
            ink,
            False,
            "right",
        )
        for h, (txt, z, c) in enumerate(
            [("Plain Codex", a, orange), ("+ Superpowers", b, blue)]
        ):
            yy = y - 0.044 - h * 0.038
            label(0.07, yy, txt, 24)
            w = 0.42 * z / [0.66, 22, 6.5][j]
            fig.add_artist(
                Rectangle(
                    (0.35, yy - 0.0135),
                    w,
                    0.027,
                    color=c,
                    lw=0,
                    transform=fig.transFigure,
                )
            )
            label(
                0.35 + w + 0.014,
                yy,
                [f"{z:.1%}", f"{z:.1f}", f"{100 * z:.2f}¢" if z < 0.2 else f"${z:.2f}"][
                    j
                ],
                24,
                ink,
                True,
            )
    label(0.07, 0.094, "Parentheses show paired 95% confidence intervals.", 20)
    fig.savefig("paired-" + name + ".png", dpi=100)
