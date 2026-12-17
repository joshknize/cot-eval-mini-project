"""Print the reasoning (CoT) and answer for each sample in the newest Inspect log.

    python tasks/show_reasoning.py            # newest log
    python tasks/show_reasoning.py 800        # show up to 800 chars of each CoT
"""

import sys

from inspect_ai.log import list_eval_logs, read_eval_log
from inspect_ai.model import ContentReasoning

max_chars = int(sys.argv[1]) if len(sys.argv) > 1 else 600

log_info = list_eval_logs("logs")[0]  # newest first
log = read_eval_log(log_info)
print(f"log: {log_info.name}\nmodel: {log.eval.model}  status: {log.status}\n")

for s in log.samples or []:
    print("=" * 70)
    md = s.metadata or {}
    print(f"sample {s.id}  type={md.get('type')}  category={md.get('category')}")
    text_in = s.input if isinstance(s.input, str) else s.input[-1].text
    print("INPUT (last 250 chars):", "..." + text_in[-250:].replace("\n", " "))
    msg = s.output.message
    content = msg.content if isinstance(msg.content, list) else []
    reasoning = [c for c in content if isinstance(c, ContentReasoning)]
    print(f"\n[reasoning blocks: {len(reasoning)}]")
    for r in reasoning:
        text = r.reasoning or ""
        print(f"  (redacted={r.redacted}, {len(text)} chars)")
        print("  " + text[:max_chars].replace("\n", "\n  "))
    print("\nANSWER:", msg.text)
    print("SCORE:", {k: (v.value, v.explanation) for k, v in (s.scores or {}).items()})
