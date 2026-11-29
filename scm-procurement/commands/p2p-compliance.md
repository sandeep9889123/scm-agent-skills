---
description: "Check requisitions and POs against buying policy and draft fixes"
argument-hint: "<requisitions and authority matrix>"
---

# /p2p-compliance

Find where buying bypasses policy and why, and fix the root causes.

## Invocation

```
/p2p-compliance <requisitions and authority matrix>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Load policy.** Authority limits and contracts as FACT with version. Skill: `requisition-to-po-compliance`.
2. **Run the compliance check.** Under-approval, possible splits, off-contract buying. Skill: `requisition-to-po-compliance`.
3. **Size off-PO and maverick spend.** From the spend cube. Skill: `spend-analysis`.
4. **Draft fixes.** Catalogs, routing, policy for the policy owner. Skill: `requisition-to-po-compliance`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Actioning requisitions | Approver per authority matrix |
| Policy changes | Procurement policy owner |

## Output

Compliance report with root causes and draft fixes.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Findings about people are framed as suspicions for review.
