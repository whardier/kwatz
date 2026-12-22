---
name: agentic-eval
description: >
  Load when adding self-critique, an evaluator-optimizer loop, test-driven refinement, a rubric, or an LLM judge to
  generated output. Covers choosing the loop, scoring, and stopping rules. Not for building agents with LangChain or
  LangGraph (python-langchain).
sources:
  - path: .reference/skills.sh/.agents/skills/agentic-eval
    date: 2026-12-21
    hash: 8fe607ac6e6fec428a9752b520646b6bfe9454938cd3541a9289b7cdaa0f1f96
---

# Agentic evaluation

Patterns for a generate, evaluate, refine loop. They are provider-neutral: `llm()` below stands for whatever call the
project uses. Use a loop only when the criteria can be stated before generation starts; without criteria, the
evaluator has nothing to hold the output to.

## Choose the loop

| Situation | Loop |
| --- | --- |
| The output can be executed or checked mechanically (code, a schema, a query) | Test-driven: generate the checks from the specification, run them, and feed the failure back. Prefer this whenever it applies. |
| Quality has several named dimensions | Evaluator-optimizer: separate generate, evaluate, and optimize steps, with a score threshold. |
| One model, a short list of pass or fail criteria | Reflection: the same model critiques its output against each criterion and revises the failures. |

## Choose the scoring

- **Outcome**: does the output achieve a stated expected result? Use it when an expected result exists.
- **Rubric**: score each dimension, then combine with weights that sum to 1. Use it for a threshold.
- **Judge**: compare two outputs against criteria and pick one. Use it to rank candidates, not to score one.

## Rules

- Write the criteria or rubric, and the threshold for "good enough", before the first generation.
- Ask the evaluator for structured output and parse it. Treat a parse failure as a failed evaluation and handle it;
  do not let it pass the output or crash the loop.
- Cap the iterations, 3 to 5. Also stop when the score has not improved since the previous iteration: more rounds
  will not converge.
- Feed back only what failed, with the evaluator's reason, not the whole evaluation.
- Log every iteration: output, evaluation, and score. The trajectory is how a bad loop is debugged.

## Shape

The exact shape matters in two places: the evaluator's contract and the stopping conditions.

```python
RUBRIC = {"accuracy": 0.4, "clarity": 0.3, "completeness": 0.3}  # weights sum to 1


def score(output: str) -> float | None:
    """Return 0 to 1, or None when the evaluation cannot be parsed."""
    raw = llm(f"Rate 1-5 for each of {list(RUBRIC)} as a JSON object.\nOutput: {output}")
    try:
        ratings = json.loads(raw)
        return sum(ratings[d] * w for d, w in RUBRIC.items()) / 5
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def refine(task: str, threshold: float = 0.8, max_iterations: int = 3) -> str:
    output = llm(f"Complete: {task}")
    best, best_score = output, -1.0
    for _ in range(max_iterations):
        current = score(output)
        if current is None:
            continue  # counts against the cap; re-evaluates the same output
        if current <= best_score:
            break  # not improving
        best, best_score = output, current
        if current >= threshold:
            break
        output = llm(f"Improve this for the task: {task}\nScore: {current}\nOutput: {output}")
    return best
```

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-langchain` (`.claude/skills/python-langchain/`): load when the loop is built as a LangGraph agent.
- `python-testing` (`.claude/skills/python-testing/`): load when writing the tests a test-driven loop runs.
