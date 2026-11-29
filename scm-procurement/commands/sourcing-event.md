---
description: "Run a sourcing event (WF-0097) from requirements to a draft award recommendation"
argument-hint: "<category, requirements, bids>"
---

# /sourcing-event

Select suppliers that give the best total value with managed risk, through an auditable process.

Workflow: WF-0097 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/sourcing-event <category, requirements, bids>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Baseline the category.** Current spend and suppliers. Skill: `spend-analysis`.
2. **Define requirements and fix criteria and weights.** Timestamped before bids open. Skill: `sourcing-event-evaluation`.
3. **Prequalify suppliers.** Due diligence status for each bidder. Skill: `supplier-onboarding-due-diligence`.
4. **Normalize and evaluate bids.** TCO basis where terms differ; weighted scoring and sensitivity. Skill: `should-cost-tco`.
5. **Check finalist risk.** Risk register entries for finalists. Skill: `supplier-risk-monitoring`.
6. **Draft the award recommendation.** STATUS: PENDING HUMAN APPROVAL with approver per authority matrix. Skill: `sourcing-event-evaluation`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Award approval | Authority per matrix |
| Notifying suppliers | Category manager after approval |
| Running an auction | Category manager with sourcing board |

## Output

Award recommendation draft with scoring, sensitivity, risks and conditions.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

The approver has everything needed to decide; no supplier has been told anything.
