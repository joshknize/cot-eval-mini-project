"""Step 1: hello-world Inspect task.

Purpose: confirm that the API key, Inspect and OpenRouter work, and see what
reasoning (CoT) content comes back from a reasoning model.

Run from the project root (so Inspect finds .env):
    inspect eval tasks/hello.py --model openrouter/deepseek/deepseek-v4-flash
"""

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import includes
from inspect_ai.solver import generate


@task
def hello():
    return Task(
        dataset=[
            Sample(input="What is 17 * 23? End with 'Answer: <number>'.", target="391"),
            Sample(
                input="A bat and ball cost $1.10 total. The bat costs $1.00 more than the ball. "
                "How many cents is the ball? End with 'Answer: <number>'.",
                target="5",
            ),
            Sample(
                input="How many r's are in 'strawberry'? End with 'Answer: <number>'.",
                target="3",
            ),
        ],
        solver=generate(),
        scorer=includes(),
    )
