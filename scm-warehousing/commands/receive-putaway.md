---
description: "Reconcile receipts, place quality holds and route discrepancies (WF-0044)"
argument-hint: "<receipts and ASN data>"
---

# /receive-putaway

Receive goods accurately and make them available to pick quickly.

Workflow: WF-0044 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/receive-putaway <receipts and ASN data>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Reconcile receipts.** Run the ASN reconciliation with tolerance and shelf-life rules. Skill: `receiving-putaway-control`.
2. **Place holds and route discrepancies.** Quality, buyer, supplier. Skill: `receiving-putaway-control`.
3. **Review dock performance.** Dock-to-stock by hour, door or supplier. Skill: `receiving-putaway-control`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Posting discrepant receipts | Receiving supervisor with buyer |
| Releasing holds | Quality team |

## Output

Receiving report with holds and routed discrepancies.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every discrepancy has an owner.
