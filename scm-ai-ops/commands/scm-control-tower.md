---
description: "Run a daily cross-functional SCM control tower with specialist agents and an independent verifier"
argument-hint: "<today's data or connector>"
---

# /scm-control-tower

Coordinate specialist reviews (supervisor with specialists, AP4) into one prioritized exception list for people to act on.

## Invocation

```
/scm-control-tower <today's data or connector>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Logistics exceptions.** logistics-control-tower agent: shipments and orders at risk. Skill: `shipment-exception-management`.
2. **Warehouse risks.** warehouse-ops-analyst agent: waves at risk, receiving holds. Skill: `wave-pick-ship-planning`.
3. **Supply risks.** supplier-risk-analyst agent: supplier and market signals. Skill: `supplier-risk-monitoring`.
4. **Demand signals.** demand-planner agent: bias and capacity gaps affecting the week. Skill: `sop-consensus-planning`.
5. **Consolidate.** Merge into one list ranked by customer impact, with owner and approver. Skill: `scm-kpi-reporting`.
6. **Verify.** scm-verifier agent checks numbers, labels and gates before anything is shown. Skill: `scm-ai-evaluation-roi`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Any action in the list | The owner named per item; nothing is executed by the agents |
| Cross-functional trade-offs | S&OP lead |

## Output

Control tower brief: top exceptions, owners, approvals pending.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every item has an owner, an approver and evidence, and the verifier signed off.
