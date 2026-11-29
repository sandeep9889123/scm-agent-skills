---
description: "Plan waves against carrier cut-offs and flag orders at risk (WF-0046)"
argument-hint: "<released orders, labor, cut-offs>"
---

# /wave-plan

Ship complete orders on time and see cut-off risk while there is time to act.

Workflow: WF-0046 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/wave-plan <released orders, labor, cut-offs>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Plan waves.** Run the wave planner with labor and buffer assumptions. Skill: `wave-pick-ship-planning`.
2. **Check shorts.** Shortages that block waves. Skill: `order-exception-management`.
3. **Draft recovery options for at-risk waves.** For the supervisor. Skill: `wave-pick-ship-planning`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Releasing waves | Warehouse supervisor |
| Substitutions | Customer service per customer rules |

## Output

Wave plan with at-risk orders and options.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every at-risk order has an option.
