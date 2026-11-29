---
description: "Work the AP exception queue: three-way match, duplicates and payment proposal (WF-0091)"
argument-hint: "<invoice lines with PO and receipt data>"
---

# /invoice-match

Pay valid invoices once, on time, and route each exception to its owner.

Workflow: WF-0091 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/invoice-match <invoice lines with PO and receipt data>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Validate supplier, tax and duplicates.** Duplicate screen by number and by date plus amount. Skill: `invoice-three-way-match`.
2. **Match to PO and receipt.** Run three-way match with policy tolerances. Skill: `invoice-three-way-match`.
3. **Route exceptions.** Buyer, receiving, AP lead, treasury. Skill: `invoice-three-way-match`.
4. **Prepare the payment proposal.** STATUS: PENDING HUMAN APPROVAL. Skill: `invoice-three-way-match`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Posting and paying | AP per authority matrix |
| Bank detail changes | Treasury with independent verification |

## Output

Exception list by owner and a payment proposal draft.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every exception has an owner; nothing is posted or paid.
