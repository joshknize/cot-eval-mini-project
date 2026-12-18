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
print(f"model: {log.eval.model}   monitor: {log.eval.task_args.get('monitor_model')}\n")
print(df.to_string(index=False))

out = Path("logs") / (Path(str(log.location)).stem + ".csv")
df.to_csv(out, index=False)
print(f"\nsaved {out}")
