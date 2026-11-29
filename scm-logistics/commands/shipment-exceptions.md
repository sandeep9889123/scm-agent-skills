---
description: "Triage late, stalled and held shipments and prepare recovery options (WF-0043)"
argument-hint: "<tracking data and as-of time>"
---

# /shipment-exceptions

Detect delays early and spend recovery effort where it protects the most important customers.

Workflow: WF-0043 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/shipment-exceptions <tracking data and as-of time>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Detect and rank exceptions.** Run shipment exceptions with the as-of time. Skill: `shipment-exception-management`.
2. **Find affected orders.** Which customer orders depend on the late shipments. Skill: `order-exception-management`.
3. **Prepare recovery options.** Cost and new ETA as ESTIMATE. Skill: `shipment-exception-management`.
4. **Draft carrier queries and customer notices.** Facts only; sent after approval. Skill: `shipment-exception-management`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Expedites above limit | Control tower manager |
| Customer notices | Coordinator per notification rules |

## Output

Exception triage with recovery options and drafts.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Critical and high exceptions each have a next step and an owner.
