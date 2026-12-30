import csv, json
import numpy as np
from pathlib import Path

manifest = json.loads(Path("../data/tasks.json").read_text())
TASKS = [
    (suite, t["id"], t["repo"])
    for suite in ("longtail-swe", "swe-bench-live")
    for t in manifest[suite]["tasks"]
]
MODEL_KEYS = ["gpt-6-luna", "gpt-6.1-terra", "gpt-6.2-sol", "gpt-6.3-astra"]
arms = ["plain", "adapted"]
x = np.full((42, 4, 5, 2, 3), np.nan)
for r in csv.DictReader(open("attempts.csv")):
    i = [t[1] for t in TASKS].index(r["task"])
    idx = (
        i,
        MODEL_KEYS.index(r["model"]),
        int(r["repeat"]) - 1,
        arms.index(r["workflow"]),
    )
    assert np.isnan(x[idx][0])
    x[idx] = int(r["solved"]), float(r["seconds"]) / 60, float(r["usd"] or "nan")
assert np.array_equal(np.isfinite(x[:, :, :, 0]), np.isfinite(x[:, :, :, 1]))
assert np.isfinite(x[:, :, :, 0]).sum(axis=(0, 1, 2)).tolist() == [800, 800, 793]
cells = np.nanmean(x, axis=2)
assert np.isfinite(cells).all()
rng = np.random.default_rng(20261218)
weights = np.zeros((10000, 42))
for suite in sorted(set(t[0] for t in TASKS)):
    repos = sorted(set(t[2] for t in TASKS if t[0] == suite))
    ids = [i for i, t in enumerate(TASKS) if t[0] == suite]
    counts = rng.multinomial(len(repos), np.ones(len(repos)) / len(repos), size=10000)
    reps = counts[:, [repos.index(TASKS[i][2]) for i in ids]]
    weights[:, ids] = reps / reps.sum(1)[:, None] * len(ids) / 42
with open("results.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["model", "arm", "metric", "plain", "mean", "change", "lo", "hi"])
    for m, k in enumerate(MODEL_KEYS + ["All"]):
        v = cells[:, m] if m < 4 else cells.mean(axis=1)
        vals = np.concatenate(
            [v.mean(0)[None], (weights @ v.reshape(42, -1)).reshape(-1, 2, 3)]
        )
        for j in [1]:
            for h, label in enumerate(["Solve pts", "Time %", "Cost %"]):
                a, b = vals[:, 0, h], vals[:, j, h]
                delta = 100 * ((b - a) if h == 0 else (b / a - 1))
                lo, hi = np.percentile(delta[1:], [2.5, 97.5])
                w.writerow(
                    [
                        k.split("-")[-1].title(),
                        arms[j],
                        label,
                        a[0],
                        b[0],
                        delta[0],
                        lo,
                        hi,
                    ]
                )

rows = list(csv.DictReader(open("delegation.csv")))
for model in MODEL_KEYS:
    pairs = {}
    for r in rows:
        if r["model"] == model:
            pairs.setdefault((r["task"], r["repeat"]), {})[r["workflow"]] = r

    def values(field):
        return np.array(
            [
                [float(p[a][field]) for a in ["inline", "delegated"]]
                for p in pairs.values()
                if all(r[field] for r in p.values())
            ]
        )

    print(model)
    for field in ["seconds", "total_usd"]:
        y = values(field)
        print(field, len(y), 100 * (y[:, 1].mean() / y[:, 0].mean() - 1))
    if model == "gpt-6-luna":
        print(
            "Coding cost / main savings",
            values("coding_usd")[:, 1].mean() / -np.diff(values("main_usd")).mean(),
        )
