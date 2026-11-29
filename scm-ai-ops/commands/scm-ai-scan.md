---
description: "Map AI opportunities across SCM workflows and place them on a value-readiness matrix"
argument-hint: "<workflows in scope>"
---

# /scm-ai-scan

Turn 'where should we use AI' into a workflow-by-workflow map with gates.

## Invocation

```
/scm-ai-scan <workflows in scope>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Decompose workflows.** Use the workflow library. Skill: `scm-ai-opportunity-scan`.
2. **Match patterns and rate.** Pattern, autonomy, value, readiness, risk. Skill: `scm-ai-opportunity-scan`.
3. **Place on the matrix.** Run the opportunity matrix. Skill: `scm-ai-opportunity-scan`.
4. **Model ROI for the top candidates.** Low, base, high. Skill: `scm-ai-evaluation-roi`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Pilot selection and budget | Business sponsor |
| Autonomy above A1 | AI governance board |

## Output

Opportunity matrix and draft sequence.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Each use case traces to a workflow step and has an evaluation requirement.
