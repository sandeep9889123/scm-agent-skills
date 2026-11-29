---
description: "Refresh the supplier risk register with market signals and mitigation options"
argument-hint: "<supplier register, signals>"
---

# /supplier-risk-review

Know which supplier failures would hurt most and what readiness would cost.

## Invocation

```
/supplier-risk-review <supplier register, signals>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Score and rank suppliers.** Run the risk register script or connector tool. Skill: `supplier-risk-monitoring`.
2. **Add market and commodity context.** Dated, cited signals. Skill: `market-intelligence-brief`.
3. **Run impact scenarios and draft mitigation.** ESTIMATE with assumptions. Skill: `supplier-risk-monitoring`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Mitigation spend | Category manager and risk owner |
| Escalation to business continuity | Risk committee |

## Output

Risk register, scenarios and mitigation drafts.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

High-risk suppliers have drivers, scenarios and options.
