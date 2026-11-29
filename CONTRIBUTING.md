# Contributing

Thank you for improving the skills. Read [AGENTS.md](AGENTS.md) first: it holds the conventions for skills, scripts, evals and style.

## Good first contributions

- Replace an ASSUMPTION default (threshold, weight, recovery rate) with a cited, dated source.
- Add a real-world edge case to a skill's `evals/cases.json`.
- Add a data contract mapping for a system you know (with the fields to verify).
- Improve a template or checklist from practitioner experience.

## Rules

- Keep every skill self-contained and portable; no tool-specific logic inside SKILL.md.
- Never weaken an approval gate or remove a claim label requirement.
- Scripts use the Python standard library only and stay deterministic.
- Do not add invented statistics or benchmarks. Cite sources with dates or label the value ASSUMPTION.
- Plain English, short sentences, no em dash or en dash characters.

## Before opening a pull request

```bash
python tools/sync_calc.py
python tools/build_prompt_library.py
python validate_plugins.py
python -m unittest discover -s tests -v
```

Describe what changed, why, and which eval cases cover it.
