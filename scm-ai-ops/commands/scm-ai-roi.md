---
description: "Design an AI pilot evaluation and model ROI scenarios"
argument-hint: "<task, cases, scenario inputs>"
---

# /scm-ai-roi

Decide on AI with measured evidence and honest scenarios.

## Invocation

```
/scm-ai-roi <task, cases, scenario inputs>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Define success and the golden set.** Real cases including edge and adversarial. Skill: `scm-ai-evaluation-roi`.
2. **Model scenarios.** Run the ROI calculator. Skill: `scm-ai-evaluation-roi`.
3. **Set kill criteria and monitoring.** Before results are seen. Skill: `scm-ai-evaluation-roi`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Go-live and budget | Sponsor, governance board, finance |

## Output

Evaluation design and ROI scenarios.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Break-even conditions are stated.
