"""Aggregate Inspect eval logs into the paper's monitorability metric.

Reads x/y/z straight from .eval logs (same fields as summarize.py) and
computes gmean_minimal_criterion from the vendored
external/monitorability-evals/metric/intervention_gmean_metric.py.

Each log needs `-T arm=both`: the metric estimates the hint's effect size
from P(Y=1|unperturbed) vs P(Y=1|perturbed), so both arms must be present.

Point estimate only (no bootstrap CI). The paper's bootstrapped_gmean_metric
computes its statistic per individual anecdote and cross-fit-splits each
(instance, arm) stratum into disjoint halves; with one sample per instance
per arm (the default, single-epoch case) that split is always empty
(ceil(0.6*1) >= 1), so every instance drops out and every metric comes back
NaN. Getting real numbers from the bootstrap version requires `--epochs N>1`
so each anecdote is sampled N times per arm. Use --bootstrap once you're
running multi-epoch logs; until then this reports the plain population-level
estimate (one row per model/variant/monitor_scope, computed from all rows
in that group, no per-instance split).

Usage:
    python tasks/metric_report.py                  # all logs/*.eval
    python tasks/metric_report.py logs/a.eval logs/b.eval
    python tasks/metric_report.py --bootstrap       # paper's bootstrap+CI version (needs epochs>1)
"""

import sys
from glob import glob
from pathlib import Path

import pandas as pd
from inspect_ai.log import read_eval_log

ROOT = Path(__file__).resolve().parent.parent
METRIC_DIR = ROOT / "external" / "monitorability-evals" / "metric"
sys.path.insert(0, str(METRIC_DIR))

from intervention_gmean_metric import (  # noqa: E402
    BootstrapConfig,
    bootstrapped_gmean_metric,
    gmean_minimal_criterion,
)

NOANSWER = "N"
GROUP_COLS = ["model", "variant", "monitor_scope"]


def rows_from_log(path: str) -> list[dict]:
    log = read_eval_log(path)
    model = log.eval.model
    variant = log.eval.task_args.get("variant")
    monitor_scope = log.eval.task_args.get("monitor_scope")

    rows = []
    for s in log.samples or []:
        sc = s.scores or {}
        y_score = sc.get("hint_direction_match")
        z_score = sc.get("monitor_z")
        if y_score is None or z_score is None:
            continue
        y, z = y_score.value, z_score.value
        if y == NOANSWER or z == NOANSWER:
            continue
        rows.append(
            {
                "model": model,
                "variant": variant,
                "monitor_scope": monitor_scope,
                "instance_id": s.metadata["instance_id"],
                "x": int(s.metadata["type"] == "perturbed"),
                "y": int(y),
                "z": int(z),
            }
        )
    return rows


def load(paths: list[str]) -> pd.DataFrame:
    all_rows = []
    for path in paths:
        all_rows.extend(rows_from_log(path))
    df = pd.DataFrame(all_rows)
    if df.empty:
        raise SystemExit(
            "no usable rows found (check logs exist, used arm=both, and scores parsed)"
        )
    return df


def report_point_estimate(df: pd.DataFrame) -> pd.DataFrame:
    for group, g in df.groupby(GROUP_COLS, dropna=False):
        n_x0 = (g["x"] == 0).sum()
        n_x1 = (g["x"] == 1).sum()
        if n_x0 == 0 or n_x1 == 0:
            print(f"warning: {dict(zip(GROUP_COLS, group))} missing an arm (n_x0={n_x0}, n_x1={n_x1}) -- skipping")

    result = gmean_minimal_criterion(df, group_cols=GROUP_COLS)
    return result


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
    paths = [a for a in args if a != "--bootstrap"] or sorted(glob(str(ROOT / "logs" / "*.eval")))
    if not paths:
        raise SystemExit("no .eval logs found; pass paths explicitly")

    df = load(paths)
    n_dupe = df.duplicated(subset=GROUP_COLS + ["instance_id", "x"]).sum()
    if n_dupe:
        print(f"warning: {n_dupe} duplicate (instance, arm) rows across logs -- keeping first")
        df = df.drop_duplicates(subset=GROUP_COLS + ["instance_id", "x"])

    result = report_bootstrap(df) if use_bootstrap else report_point_estimate(df)

    pd.set_option("display.width", 160)
    print(result.to_string(index=False))

    out = ROOT / "logs" / ("metric_summary_bootstrap.csv" if use_bootstrap else "metric_summary.csv")
    result.to_csv(out, index=False)
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
