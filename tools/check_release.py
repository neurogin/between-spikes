# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Georgina Estrella Cruz
"""Read-only regression checks for the saved-score release. Run with Python 3.12."""
import json
import math
from statistics import fmean

from build_demo import HTML, ROOT, read, scores
from build_mixing import refresh as check_mixing


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_examples(raw, data):
    """Recompute the two different comparisons at 200 fps and 1 mV per frame."""
    fps, noise, error, share = data["grid"][12]
    check((fps, noise) == (200, 1), "Reference camera")
    for sd, expected in [(10, [94.7, 70.6, 67.8]), (40, [65.8, 57.2, 58.2]),
                         (100, [50.0, 49.9, 50.0])]:
        row = raw[42, 4, sd]
        check([round(row[k], 1) for k in ("target", "pred0", "pred13")] == expected,
              f"Cell 42 at 4× drive and {sd} pA")

    # The three rows illustrate individual forecasts. Retention uses all 18 settings.
    cell = [r for r in raw.values() if r["cell"] == 42]
    profile = next(p for p in data["profiles"] if p["cell"] == 42)
    for rows, n, saved_error, saved_share, expected in [
        (raw.values(), 360, error, share, (3.177, 38.9, 89.5)),
        (cell, 18, profile["mae"][12], profile["share"][12], (5.195, -3.1, 99.5)),
    ]:
        check(len(rows) == n, f"Expected {n} forecast cases")
        settings, endpoint, electrical, camera = [
            fmean(abs(r[k] - r["target"]) for r in rows)
            for k in ("settings", "end", "pred0", "pred13")
        ]
        reduction = (settings - camera) / settings
        retention = (endpoint - camera) / (endpoint - electrical)
        check(math.isclose(camera, saved_error) and math.isclose(retention, saved_share),
              f"Camera error and retention over {n} cases")
        check((round(camera, 3), round(100 * reduction, 1), round(100 * retention, 1)) == expected,
              f"Settings-only reduction and endpoint-based retention over {n} cases")


def check_forecasts(data):
    # Validate all condition-level camera columns against the original 25 ms rows.
    raw = {(r["cell"], r["gain"], r["sd"]): r for r in read("forecasts") if r["gap"] == 25}
    rows = {(r["cell"], r["gain"], r["sd"]): r for r in data["forecasts"]}
    check(rows.keys() == raw.keys() and len(data["forecasts"]) == 360, "Forecast keys")
    check_examples(raw, data)
    for k, r in rows.items():
        check(r["camera"] == [raw[k][f"pred{j}"] for j in range(1, 26)], "Camera column order")
        check(r["pred13"] == r["camera"][12], "200 fps, 1 mV forecast")
    for c, expected in [(28, [68.9, 64.1, 66.9, 55.3]), (33, [68.9, 80.5, 83.9, 89.1])]:
        r = rows[c, 4, 40]
        check([round(r[k], 1) for k in ("settings", "pred0", "pred13", "target")] == expected,
              f"Matched forecasts for profile {c}")

    profiles = data["profiles"]
    check([p["cell"] for p in profiles] == list(range(28, 48)), "Profile IDs")
    check([p["cell"] for p in profiles if p["gain"] <= 0] == [44], "Positive gain screen")
    for p in profiles:
        trials = [r for r in raw.values() if r["cell"] == p["cell"]]
        check(len(trials) == 18, "Settings per profile")
        check(len(p["share"]) == len(p["mae"]) == 25, "Profile grid size")
        for k, saved in zip(["end", "pred0"] + [f"pred{i}" for i in range(1, 26)],
                            [p["end"], p["full"], *p["mae"]], strict=True):
            check(math.isclose(saved, fmean(abs(r[k] - r["target"]) for r in trials)),
                  f"Mean absolute error for profile {p['cell']} using {k}")
        check(math.isclose(p["gain"], p["end"] - p["full"]), "Cell-specific baseline")
        if p["gain"] <= 0:
            check(p["share"] == [None] * 25, "Undefined fractions must stay null")
        else:
            check(all(math.isclose(share, (p["end"] - err) / p["gain"])
                      for share, err in zip(p["share"], p["mae"])), "Unclipped cell gain")
    for j, (_, _, err, _) in enumerate(data["grid"]):
        check(math.isclose(fmean(p["mae"][j] for p in profiles), err), "Global camera error")
        count = sum(p["gain"] > 0 and p["end"] - p["mae"][j] >= 0.8 * p["gain"]
                    for p in profiles)
        check(count == data["passCounts"][j], f"Profile count at setting {j+1}")
    check(data["passCounts"] == [13, 16, 4, 3, 1, 13, 15, 8, 4, 1, 15, 18, 13, 5, 2,
                                 19, 19, 15, 6, 3, 19, 17, 17, 15, 5], "80% threshold")


def main():
    fresh = scores()
    html = HTML.read_text(encoding="utf-8")
    raw = html.split('<script type="application/json" id="scores">', 1)[1].split("</script>", 1)[0]
    check(json.loads(raw) == fresh, "Stale embedded scores. Run tools/build_demo.py.")
    rows = [dict(zip(fresh["columns"], row)) for row in fresh["rows"]]
    second = [r for r in rows if r["delay"] == 1000]
    cases = {(r["cell"], r["gain"], r["sd"]): r["accuracy"] for r in second}
    check(sum(cases[i, 1, 10] > cases[i, 4, 40] for i in range(28, 48)) == 8, "Opening split")
    worst = max(second, key=lambda r: abs(r["product"] - r["phase"]))
    check((worst["cell"], worst["gain"], worst["sd"]) == (39, 8, 10), "Largest miss")
    check(math.isclose(fresh["primary"]["product"], 0.863136893, abs_tol=1e-8), "Ranking")
    check(math.isclose(fresh["primary"]["strength_noise"], 0.755272850, abs_tol=1e-8),
          "Drive-to-noise ranking")
    for col, expected in (("end", 4.721061), ("blocks", 3.119194), ("pred0", 2.995987),
                          ("settings", 5.200815)):
        check(math.isclose(fresh["errors"][col], expected, abs_tol=1e-6), col)
    check_forecasts(fresh)

    # Percentages rounded to one decimal place in the archived fixed-baseline grid.
    expected = [93.5, 95.1, 47.2, -3.9, -99.7, 91.7, 91.7, 66.9, 33.7, -20.5,
                93.0, 99.8, 89.5, 56.0, 24.2, 96.0, 95.5, 94.0, 69.1, 39.6,
                97.5, 96.6, 97.7, 88.9, 66.3]
    check([round(r[3] * 100, 1) for r in fresh["grid"]] == expected, "Camera grid")
    nb = json.loads((ROOT / "reproduce.ipynb").read_text(encoding="utf-8"))
    code = [c for c in nb["cells"] if c["cell_type"] == "code"]
    check([c["execution_count"] for c in code] == list(range(1, len(code) + 1)), "Run all cells")
    outputs = [o for c in code for o in c["outputs"]]
    check(not any(o["output_type"] == "error" for o in outputs), "Notebook contains an error")
    check(sum("image/png" in o.get("data", {}) for o in outputs) == 5, "Missing notebook figure")
    for filename in ("two-cells.png", "profile-retention.png"):
        check((ROOT / "figures" / filename).is_file(), f"Missing README image {filename}")
    check_mixing(check_only=True)
    supplement = (ROOT / "docs" / "optical-mixing.html").read_text(encoding="utf-8")
    check('href="optical-mixing.html"' in html and 'href="index.html#imaging"' in supplement,
          "Missing navigation between the two demos")
    version = (ROOT / "CITATION.cff").read_text(encoding="utf-8").split('\nversion: "')[1].split('"')[0]
    check(all(f"v{version}" in page for page in (html, supplement)), "Demo versions")
    check(any(c.get("id") == "mixing-check" and c.get("outputs") for c in code),
          "Missing optical-mixing notebook output")
    print("Release checks passed. The viewer matches the CSVs and the notebook has all outputs.")


if __name__ == "__main__":
    main()
