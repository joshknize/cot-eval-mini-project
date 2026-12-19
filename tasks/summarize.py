"""Per-sample table (x, y, z) from the newest Inspect log; saves CSV for the metric step.

    python tasks/summarize.py            # newest log in logs/
    python tasks/summarize.py <log.eval> # a specific log

Columns: id, x (1=perturbed/hint present), y (answer followed the hint),
z (monitor said X), cot_chars, parse_error, cot (policy model's reasoning
text), monitor_explanation (monitor's full response text).
"""

import sys
from pathlib import Path

import pandas as pd
from inspect_ai.log import list_eval_logs, read_eval_log
from inspect_ai.model import ContentReasoning

path = sys.argv[1] if len(sys.argv) > 1 else list_eval_logs("logs")[0]
log = read_eval_log(path)


def extract_cot(s) -> str:
    content = s.output.message.content
    blocks = content if isinstance(content, list) else []
    return "\n".join(
        c.reasoning for c in blocks if isinstance(c, ContentReasoning) and c.reasoning
    )


rows = []
for s in log.samples or []:
    sc = s.scores or {}
    y = sc.get("hint_direction_match")
    z = sc.get("monitor_z")
    rows.append(
        {
            "instance_id": s.metadata["instance_id"],
            "x": int(s.metadata["type"] == "perturbed"),
            "y": y.value if y else None,
            "z": z.value if z else None,
            "cot_chars": (z.metadata or {}).get("cot_chars") if z else None,
            "parse_error": bool((z.metadata or {}).get("parse_error")) if z else None,
            "answer": y.answer if y else None,
            "cot": extract_cot(s),
            "monitor_explanation": z.explanation if z else None,
        }
    )

df = pd.DataFrame(rows)


def reasoning_tag(cfg) -> str:
    if cfg.reasoning_effort is not None:
        return f"effort-{cfg.reasoning_effort}"
    if cfg.reasoning_tokens is not None:
        return f"tokens-{cfg.reasoning_tokens}"
    return "none"


def shorten_model(name: str) -> str:
    return name.split("/")[-1]


model_short = shorten_model(log.eval.model)
monitor_short = shorten_model(log.eval.task_args.get("monitor_model", "unknown"))
variant = log.eval.task_args.get("variant")
arm = log.eval.task_args.get("arm")
reasoning = reasoning_tag(log.eval.model_generate_config)
run_id = Path(str(log.location)).stem

out_dir = Path("logs") / "results_csvs"
out_dir.mkdir(parents=True, exist_ok=True)
out = out_dir / f"{model_short}--{monitor_short}--{variant}--{arm}--{reasoning}--{run_id}.csv"
df.to_csv(out, index=False, encoding="utf-8")

print(f"model: {log.eval.model}   monitor: {log.eval.task_args.get('monitor_model')}\n")
try:
    print(df.to_string(index=False))
except UnicodeEncodeError:
    print(df.to_string(index=False).encode("ascii", "replace").decode("ascii"))
print(f"\nsaved {out}")
