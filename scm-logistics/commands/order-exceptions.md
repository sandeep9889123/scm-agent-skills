---
description: "Triage order exceptions with ATP, allocation policy and customer options"
argument-hint: "<open orders and inventory>"
---

# /order-exceptions

Promise only what can be delivered and allocate shortages by a stated policy.

## Invocation

```
/order-exceptions <open orders and inventory>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Compute ATP and allocate.** Run order exceptions with the stated policy. Skill: `order-exception-management`.
2. **Check inbound shipments at risk.** Late inbound changes cover. Skill: `shipment-exception-management`.
3. **Draft options and customer messages.** For customer service approval. Skill: `order-exception-management`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Allocation between customers | Customer service or S&OP lead |
| Customer messages | Customer service representative |

## Output

Order triage with options and message drafts.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every partial or backorder has options.
