---
description: "Audit freight invoices against contract and draft disputes and the payment list (WF-0042)"
argument-hint: "<freight invoices and contract rates>"
---

# /freight-audit

Pay carriers the contracted amount once and on time, and recover overcharges with evidence.

Workflow: WF-0042 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/freight-audit <freight invoices and contract rates>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Match invoices to shipments and POD.** Hold missing POD. Skill: `freight-invoice-audit`.
2. **Re-rate against contract.** Run the freight audit script or connector tool. Skill: `freight-invoice-audit`.
3. **Check tolerance and accessorials.** Variances above tolerance need approval. Skill: `freight-invoice-audit`.
4. **Draft disputes and the approval list.** Evidence per dispute; STATUS: PENDING HUMAN APPROVAL. Skill: `freight-invoice-audit`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Variances above tolerance | Transportation manager |
| Payment release | Accounts payable |
| Disputes | Freight audit analyst after approval |

## Output

Audit table, dispute drafts and approval list.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Candidate overcharge is evidenced invoice by invoice.
