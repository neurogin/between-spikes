# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Georgina Estrella Cruz
"""Check the saved optical-mixing data and refresh the standalone viewer."""
import cmath
import csv
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "mixing"
HTML = ROOT / "docs" / "optical-mixing.html"
TAG = '<script type="application/json" id="dataset">'
METHODS = ("clean", "raw", "coded", "single", "oracle")
METRICS = "lag mae false_sync true_sync lead power far native_mae native_align native_corr".split()
FREQUENCY = 2 * math.pi * 20 / 1000  # rad/ms
BASIS = [cmath.exp(-1j * FREQUENCY * (i + 0.5)) for i in range(100)]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(name, length):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == length, f"Unexpected row count in {name}")
    return rows


def key(row):
    return row["scenario"], float(row["leak"]), int(row["photons"])


def lag_ms(pair):
    """Relative phase of two 100-frame waveforms. A positive estimate means A leads."""
    require(len(pair) == 2 and all(len(row) == len(BASIS) for row in pair), "Trace length")
    a, b = [sum(v * z for v, z in zip(trace, BASIS)) for trace in pair]
    return cmath.phase(a * b.conjugate()) / FREQUENCY


def check_reference(scores):
    # Each field contributes the same number of shifted and aligned trials.
    fields = read("reference_fields.csv", 640)
    for method in METHODS:
        part = [r for r in fields if r["method"] == method]
        require(sorted(int(r["field"]) for r in part) == list(range(128)), "Reference fields")
        for column in METRICS:
            mean = statistics.fmean(float(r[column]) for r in part)
            require(math.isclose(mean, scores[method][column], abs_tol=1e-10),
                    f"Reference mismatch for {method} {column}")
    for method, expected in (("raw", (0.943, 22.1, 34.4)), ("coded", (0.568, 8.3, 52.3)),
                             ("single", (0.567, 8.2, 52.1))):
        row = scores[method]
        require((round(row["mae"], 3), round(row["false_sync"], 1),
                 round(row["true_sync"], 1)) == expected, f"README summary for {method}")


def payload():
    settings = {(s, leak, dose) for dose in (4000, 25000, 100000, 400000)
                for s in ("stable", "drift", "spill")
                for leak in ((0, .10, .25, .40) if s == "stable" else (.25,))}
    rows = read("scores.csv", 120)
    scores = {(key(r), r["method"]): {k: float(r[k]) for k in METRICS} for r in rows}
    require(set(scores) == {(k, m) for k in settings for m in METHODS}, "Score grid")
    ci = {(key(r), r["comparison"]): [float(r[k]) for k in ("delta", "lower", "upper")]
          for r in read("comparisons.csv", 48) if r["metric"] == "mae"}
    # The pooled covariance check was run at fixed 25% recording leakage only.
    pooled = {(r["scenario"], int(r["photons"]), r["test"], r["method"]):
              [float(r["pooled_r"]), int(r["non_psd_fields"])]
              for r in read("covariance.csv", 144)}
    examples = json.loads((DATA / "examples.json").read_text(encoding="utf-8"))
    require(len(examples) == 24 and {key(x) for x in examples} == settings, "Example grid")
    output = {}
    for ex in examples:
        case = scenario, leakage, dose = key(ex)
        require(ex["ids"] == [44, 45, 43, 34], "Example profile order")
        require(set(ex["traces"]) == set(ex["lags"]) == set(METHODS), "Example methods")
        for m in METHODS:
            require(abs(lag_ms(ex["traces"][m]) - ex["lags"][m]) < 2e-5, f"Lag {case} {m}")
        require(math.isclose(ex["lags"]["clean"], 1.46), "Imposed lag")
        measures = {m: scores[case, m] for m in METHODS}
        intervals = {m: ci[case, "coded - " + m] for m in ("raw", "single")}
        for m, (change, low, high) in intervals.items():
            require(math.isclose(change, measures["coded"]["mae"] - measures[m]["mae"],
                                 abs_tol=1e-10) and low <= high, f"Timing comparison {case} {m}")
        cov = {t: {m: pooled[scenario, dose, t, m] for m in ("clean", "raw", "coded", "adjusted")}
               for t in ("native", "aligned")}
        block = dict(ex, scores=measures, ci=intervals, pooled=cov)
        output.setdefault(scenario, {})[f"{leakage:.2f}_{dose}"] = block
    anchor = output["stable"]["0.25_100000"]
    check_reference(anchor["scores"])
    require([round(anchor["lags"][k], 2) for k in ("clean", "raw", "coded")] ==
            [1.46, -1.92, .90], "Opening example")
    require(anchor["ci"]["single"][1] < 0 < anchor["ci"]["single"][2],
            "Reference interval for coding vs. sequential calibration")
    dim = output["stable"]["0.25_4000"]["scores"]
    require(dim["coded"]["mae"] > dim["raw"]["mae"], "Low-light example")
    return output


def refresh(check_only=False):
    html = HTML.read_text(encoding="utf-8")
    require(html.count(TAG) == 1, "Missing or repeated payload")
    before, rest = html.split(TAG)
    previous, end, after = rest.partition("</script>")
    require(end, "Data block not closed")
    encoded = json.dumps(payload(), allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    if check_only:
        require(previous == encoded, "Stale optical data. Run python tools/build_mixing.py")
    elif previous != encoded:
        HTML.write_text(before + TAG + encoded + end + after, encoding="utf-8", newline="\n")
    print("Optical mixing verified across 24 settings, 120 waveform pairs and 128 reference fields.")


if __name__ == "__main__":
    refresh()
