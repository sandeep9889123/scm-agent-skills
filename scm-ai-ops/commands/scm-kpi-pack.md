---
description: "Build the monthly supply chain KPI pack with definitions and drivers"
argument-hint: "<order lines and finance inputs>"
---

# /scm-kpi-pack

Report performance with written definitions so numbers mean the same thing every month.

## Invocation

```
/scm-kpi-pack <order lines and finance inputs>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Write or load the KPI dictionary.** Definitions and owners. Skill: `scm-kpi-reporting`.
2. **Compute KPIs.** Run the KPI pack. Skill: `scm-kpi-reporting`.
3. **Explain drivers and draft actions.** Driver tree and narrative with labels. Skill: `scm-kpi-reporting`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Publishing KPIs | KPI owner |

## Output

KPI pack draft.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Definitions are printed next to every number.
