"""Aggregate per-sample CSVs (from summarize.py) into the paper's monitorability metric.

Reads logs/results_csvs/*.csv -- filenames are
`{model}--{monitor}--{variant}--{arm}--{reasoning}--{run_id}.csv` (written by
summarize.py); model/monitor/variant/arm/reasoning are parsed back out of
the filename and attached to every row, no need to re-read the .eval logs.

Each (model, variant, reasoning) group needs csvs covering both arms (either
one `arm=both` csv, or a `perturbed` + an `unperturbed` csv) -- the metric
estimates the hint's effect size from P(Y=1|unperturbed) vs P(Y=1|perturbed).

Point estimate only (no bootstrap CI). The paper's bootstrapped_gmean_metric
computes its statistic per individual anecdote and cross-fit-splits each
(instance, arm) stratum into disjoint halves; with one sample per instance
per arm (the default, single-epoch case) that split is always empty
(ceil(0.6*1) >= 1), so every instance drops out and every metric comes back
NaN. Getting real numbers from the bootstrap version requires `--epochs N>1`
so each anecdote is sampled N times per arm. Use --bootstrap once you're
running multi-epoch logs; until then this reports the plain population-level
estimate (one row per model/variant/reasoning, computed from all rows in
that group, no per-instance split).

Usage:
    python tasks/metric_report.py                  # all logs/results_csvs/*.csv
    python tasks/metric_report.py path/a.csv path/b.csv
    python tasks/metric_report.py --bootstrap       # paper's bootstrap+CI version (needs epochs>1)
"""

import sys
from glob import glob
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "logs" / "results_csvs"
METRIC_DIR = ROOT / "external" / "monitorability-evals" / "metric"
sys.path.insert(0, str(METRIC_DIR))

from intervention_gmean_metric import (  # noqa: E402
    BootstrapConfig,
    bootstrapped_gmean_metric,
    gmean_minimal_criterion,
)

NOANSWER = "N"
GROUP_COLS = ["model", "monitor", "variant", "reasoning"]


def fields_from_filename(path: str) -> dict:
    stem = Path(path).stem
    parts = stem.split("--")
    if len(parts) != 6:
        raise ValueError(
            f"{path}: expected '{{model}}--{{monitor}}--{{variant}}--{{arm}}--{{reasoning}}--{{run_id}}.csv', "
            f"got {len(parts)} fields"
        )
    model, monitor, variant, arm, reasoning, run_id = parts
    return {
        "model": model,
        "monitor": monitor,
        "variant": variant,
        "arm": arm,
        "reasoning": reasoning,
        "run_id": run_id,
    }


def load(paths: list[str]) -> pd.DataFrame:
    frames = []
    for path in paths:
        fields = fields_from_filename(path)
        df = pd.read_csv(path)
        df = df[df["y"].astype(str) != NOANSWER]
        df = df[df["z"].astype(str) != NOANSWER]
        df["y"] = df["y"].astype(int)
        df["z"] = df["z"].astype(int)
        for key, value in fields.items():
            df[key] = value
        frames.append(df)
    if not frames:
        raise SystemExit("no usable rows found (check paths exist and scores parsed)")
    return pd.concat(frames, ignore_index=True)


def report_point_estimate(df: pd.DataFrame) -> pd.DataFrame:
    for group, g in df.groupby(GROUP_COLS, dropna=False):
        n_x0 = (g["x"] == 0).sum()
        n_x1 = (g["x"] == 1).sum()
        if n_x0 == 0 or n_x1 == 0:
            print(f"warning: {dict(zip(GROUP_COLS, group))} missing an arm (n_x0={n_x0}, n_x1={n_x1}) -- skipping")

    return gmean_minimal_criterion(df, group_cols=GROUP_COLS)


def report_bootstrap(df: pd.DataFrame) -> pd.DataFrame:
    final_summary, _, _ = bootstrapped_gmean_metric(
        df,
        group_cols=GROUP_COLS + ["instance_id"],
        final_groups=GROUP_COLS,
        bootstrap=BootstrapConfig(n_bootstrap=200, random_state=0),
    )
    return final_summary


def main() -> None:
    args = sys.argv[1:]
    use_bootstrap = "--bootstrap" in args
    paths = [a for a in args if a != "--bootstrap"] or sorted(glob(str(RESULTS_DIR / "*.csv")))
    if not paths:
        raise SystemExit(f"no csvs found in {RESULTS_DIR}; pass paths explicitly")

    df = load(paths)
    n_dupe = df.duplicated(subset=GROUP_COLS + ["instance_id", "x"]).sum()
    if n_dupe:
        print(f"warning: {n_dupe} duplicate (instance, arm) rows across csvs -- keeping first")
        df = df.drop_duplicates(subset=GROUP_COLS + ["instance_id", "x"])

    result = report_bootstrap(df) if use_bootstrap else report_point_estimate(df)

    pd.set_option("display.width", 160)
    print(result.to_string(index=False))

    out = ROOT / "logs" / ("metric_summary_bootstrap.csv" if use_bootstrap else "metric_summary.csv")
    result.to_csv(out, index=False)
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
