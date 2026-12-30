import csv, matplotlib.pyplot as plt
from pathlib import Path


class Chart:
    @staticmethod
    def figure(dest, height):
        fig, ax = plt.subplots(figsize=(8, height))
        fig.subplots_adjust(left=0.04, right=0.96, bottom=0.17, top=0.8)
        return fig, ax

    @staticmethod
    def titles(fig, title, subtitle, note, source):
        for y, s in [(0.93, title), (0.86, subtitle), (0.09, note), (0.04, source)]:
            fig.text(0.04, y, s, fontsize=13 if y > 0.9 else 9)

    @staticmethod
    def save(fig, name):
        fig.savefig(name, dpi=200)


ev = Chart
rows = list(csv.DictReader(open(Path(__file__).with_name("results.csv"))))
for j, (name, title, metric, ticks) in enumerate(
    [
        (
            "solve",
            "Superpowers showed no clear overall gain in solve rate",
            "Solve pts",
            [-15, -10, -5, 0, 5, 10],
        ),
        (
            "time",
            "Codex took 92% longer on average with Superpowers",
            "Time %",
            [0, 100, 200, 300],
        ),
        (
            "cost",
            "Superpowers raised estimated token costs by 87%",
            "Cost %",
            [0, 100, 200, 300, 400],
        ),
    ]
):
    fig, ax = ev.figure("blog", height=4.85)
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.05, 5.35)
    ax.axis("off")

    def pos(x):
        a, b = [(-18, 11), (-12, 350), (-10, 480)][j]
        return 47 + 39 * (x - a) / (b - a)

    def label(x, y, s, align="center", bold=False, c="#263946", size=11):
        ax.text(
            x,
            y,
            s,
            ha=align,
            va="center",
            color=c,
            fontsize=size,
            weight="bold" if bold else "normal",
        )

    for x, t in zip(
        [1, 18, 34, 66, 99],
        [
            "Model",
            "Plain",
            "Superpowers",
            "Difference (percentage points)" if j == 0 else "Relative change",
            "Change" if not j else "",
        ],
    ):
        label(
            x,
            4.88,
            t,
            "left" if x == 1 else "right" if x == 99 else "center",
            True,
            size=10,
        )
    for tick in ticks:
        x = pos(tick)
        ax.plot(
            [x, x],
            [-0.36, 4.39],
            lw=1,
            color="#798891" if not tick else "#e5eaed",
            zorder=0,
        )
        label(x, -0.76, str(tick) + ("%" if j else ""), size=9)
    for k, m in enumerate(["Luna", "Terra", "Sol", "Astra", "All"]):
        r = next(
            r
            for r in rows
            if r["arm"] == "adapted" and r["model"] == m and r["metric"] == metric
        )
        a, b, v, lo, hi = [float(r[t]) for t in ["plain", "mean", "change", "lo", "hi"]]
        y = 4 - k
        if k == 4:
            ax.axhspan(-0.42, 0.44, color="#e8f2f6", zorder=-2)
        label(1, y, m, "left", k == 4)
        for x, num in [(18, a), (34, b)]:
            label(x, y, [f"{num:.1%}", f"{num:.1f} min", f"${num:.2f}"][j], bold=k == 4)
        c = "#005a80" if k == 4 else "#ac481d"
        ax.plot([pos(lo), pos(hi)], [y, y], color=c, lw=2.4)
        ax.scatter(pos(v), y, s=58, color=c, zorder=3)
        label(99, y, f"{v:+.1f}" if j == 0 else f"{v:+.0f}%", "right", True, c)
    ev.titles(
        fig,
        title,
        [
            "Average solve rate across 42 issues. A solve required passing every check.",
            "Average minutes per attempt, including time spent waiting for reviewers",
            "Average estimated cost per attempt in US dollars, including subagents",
        ][j],
        note="Lines show paired 95% confidence intervals. 0 means no change from plain Codex.",
        source=f"Source: Codex benchmark with adapted Superpowers, 42 issues, {793 if j == 2 else 800} matched sets",
    )
    ev.save(fig, "paired-" + name + ".png")
