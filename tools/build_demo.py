# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Georgina Estrella Cruz
"""Refresh the portable demo from the released CSVs. Python 3.12, standard library only."""
import csv
import itertools
import json
import math
from pathlib import Path
from statistics import correlation, fmean

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "docs" / "index.html"
CELLS = list(range(28, 48))
DELAYS = (500, 1000)
GAINS = (0.25, 0.5, 1, 2, 4, 8)
NOISE = (10, 40, 100)


def read(name):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]
    require(all(math.isfinite(v) for row in rows for v in row.values()), f"Nonfinite {name} value")
    return rows


def require(valid, detail):
    if not valid:
        raise ValueError(detail)


def ranks(values):
    """One-based average ranks, including ties."""
    positions = {}
    for i, value in enumerate(sorted(values), 1):
        positions.setdefault(value, []).append(i)
    return [fmean(positions[v]) for v in values]


def rho(rows, x, y):
    return correlation(ranks([r[x] for r in rows]), ranks([r[y] for r in rows]))


def mae(rows, col):
    """Mean absolute error in forecast accuracy, in percentage points."""
    return fmean(abs(r[col] - r["target"]) for r in rows)


def profile_scores(cell, rows, camera_cols):
    """Compute gain within this profile across all 18 conditions."""
    end, full = mae(rows, "end"), mae(rows, "pred0")
    gain = end - full
    errors = [mae(rows, col) for col in camera_cols]
    # Eligibility here only requires positive gain. This is an exploratory screen.
    # Show negative and >100% shares unaltered. Undefined shares become JSON null.
    share = [(end - e) / gain if gain > 0 else None for e in errors]
    return dict(cell=cell, end=end, full=full, gain=gain, mae=errors, share=share)


def scores():
    # Avoid merging the separate 10 ms check with the main 25 ms design.
    p = [r for r in read("product") if r["gap"] == 25]
    f = [r for r in read("forecasts") if r["gap"] == 25]
    def key(r):
        return r["cell"], r["gain"], r["sd"]

    late = {(*key(r), r["delay"]): r for r in p}
    forecast = {key(r): r for r in f}
    require(len(p) == 720 and set(late) == set(itertools.product(CELLS, GAINS, NOISE, DELAYS)),
            "Incomplete or duplicated outcome rows")
    require(len(f) == 360 and set(forecast) == set(itertools.product(CELLS, GAINS, NOISE)),
            "Incomplete or duplicated forecast rows")
    for r in p:
        require(math.isclose(r["product"], r["separation"] * r["stability"], abs_tol=1e-12),
                "Timing product mismatch")
    for k, r in forecast.items():
        for col, dest in [("accuracy", "check"), ("product", "mean_s")]:
            r[dest] = fmean(late[(*k, d)][col] for d in DELAYS)
        require(math.isclose(r["check"], r["target"], rel_tol=0, abs_tol=1e-10),
                "Late target mismatch")

    # Primary comparison ranks 18 settings separately at each delay.
    groups = [[r for r in p if r["cell"] == c and r["delay"] == d]
              for c in CELLS for d in DELAYS]
    primary = {v: fmean(rho(group, v, "accuracy") for group in groups)
               for v in ("product", "separation", "stability", "strength_noise")}
    # Separate control ranks after averaging over delays.
    by_cell = {c: [r for r in f if r["cell"] == c] for c in CELLS}
    control = {v: fmean(rho(group, v, "target") for group in by_cell.values())
               for v in ("mean_s", "settings")}

    # The heatmap uses all 360 conditions, including profiles without positive gain.
    errors = {v: mae(f, v) for v in ("end", "pred0", "blocks", "settings")}
    gain = errors["end"] - errors["pred0"]
    require(gain > 0, "The fixed-baseline ratio needs a positive reference gain")
    grid = []
    settings = read("camera")
    expected = list(itertools.product((50, 100, 200, 500, 1000), (0, 0.25, 1, 2, 4)))
    require(len(settings) == len(expected), "Expected 25 camera settings")
    camera_cols = []
    for j, (s, pair) in enumerate(zip(settings, expected), 1):
        require((s["fps"], s["noise"]) == pair and s["setting"] == j, "Camera key mismatch")
        camera_cols.append(f"pred{j}")
        err = mae(f, f"pred{j}")
        grid.append([int(s["fps"]), s["noise"], err, (errors["end"] - err) / gain])

    # The two-profile comparison fixes the camera at 200 fps, 1 mV.
    require(grid[12][:2] == [200, 1], "Unexpected pred13 camera setting")
    fields = ("cell", "gain", "sd", "target", "settings", "end", "pred0", "blocks", "pred13")
    forecasts = [{**{k: r[k] for k in fields}, "camera": [r[col] for col in camera_cols]}
                 for r in f]
    profiles = [profile_scores(c, rows, camera_cols) for c, rows in by_cell.items()]
    counts = [sum(s is not None and s >= 0.8 for s in shares)
              for shares in zip(*(p["share"] for p in profiles), strict=True)]

    traces = [[r["ms"], r["one"], r["two"]] for r in read("traces")]
    require([t[0] for t in traces] == [150.25 + i / 4 for i in range(400)], "Trace times changed")
    columns = ["cell", "delay", "gain", "sd", "separation", "stability", "product", "phase", "accuracy"]
    return dict(columns=columns, rows=[[r[k] for k in columns] for r in p], traces=traces,
                primary=primary, control=control, errors=errors, grid=grid,
                forecasts=forecasts, profiles=profiles, passCounts=counts)


def main():
    data = scores()
    html = HTML.read_text(encoding="utf-8")
    tag = '<script type="application/json" id="scores">'
    require(html.count(tag) == 1, "Missing or duplicate data block")
    top, body = html.split(tag)
    _, end, bottom = body.partition("</script>")
    require(end, "Missing end of data block")
    payload = json.dumps(data, allow_nan=False, separators=(",", ":"))
    fresh = top + tag + payload + end + bottom
    if html != fresh:
        HTML.write_text(fresh, encoding="utf-8", newline="\n")
    print("Demo verified against 720 late scores, 360 forecasts and 20 profiles at 25 camera settings.")


if __name__ == "__main__":
    main()
