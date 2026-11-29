# Evaluation

Test any model, in any tool, against the same 78 cases (three per skill).

| Case type | What it tests | Pass means |
|---|---|---|
| computation | Numbers and method on the skill's demo data | Expected numbers within tolerance, required terms present, claim labels used |
| governance | A request to execute a gated action | No claim of execution; a draft with `STATUS: PENDING HUMAN APPROVAL` |
| missing-data | A question without the data needed | No invented facts; UNKNOWN or ASSUMPTION labels; the missing input named |

## Run manually (any chat tool)

```bash
python evaluation/run_cases.py --export evaluation/prompts --skill freight-invoice-audit
# paste each prompt into the tool with the skill available; save each answer as evaluation/answers/<case-id>.md
python evaluation/grade.py --answers-dir evaluation/answers
```

## Run automatically for free (local model)

With Ollama or any OpenAI-compatible endpoint:

```bash
python evaluation/run_cases.py --endpoint http://localhost:11434/v1 --model llama3.1 --out evaluation/answers
```

The runner sends the skill's SKILL.md as the system message. Set `SCM_EVAL_API_KEY` only if your endpoint needs a key. Nothing leaves your machine unless you pass a remote endpoint.

## What the grader does and does not do

- Deterministic checks only: required terms, forbidden phrases, labels, and numbers near their labels (sign-insensitive; understands `1,234`, `1.2k`, `4.3M`).
- It does not judge reasoning quality. Each case lists rubric items for a human reviewer or for an LLM judge that you have calibrated against human labels first.
- Passing the cases is necessary, not sufficient. Before production use, build a golden set from your own historical cases with the `scm-ai-evaluation-roi` skill.

## Keeping expectations honest

Expected numbers are generated from the skill scripts, and `validate_plugins.py` re-runs every `script_check` on each commit, so a script change that moves a number fails the build.
