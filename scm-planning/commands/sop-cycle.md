---
description: "Run the monthly consensus demand planning cycle (WF-0033) up to the demand review"
argument-hint: "<plan table, history, capacity>"
---

# /sop-cycle

Prepare one demand plan that supply and finance can execute, with every override explained and every capacity gap visible before the meeting.

Workflow: WF-0033 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/sop-cycle <plan table, history, capacity>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Cleanse history and generate the statistical baseline.** Accuracy and FVA of last cycle included. Skill: `demand-forecasting`.
2. **Layer events and collect sales and marketing input.** Assumption log with reason and owner for each override. Skill: `sop-consensus-planning`.
3. **Check overrides and capacity.** Run the consensus check; flag undocumented overrides and capacity gaps. Skill: `sop-consensus-planning`.
4. **Assess inventory impact.** What the plan means for safety stock and working capital, as ESTIMATE. Skill: `inventory-optimization`.
5. **Assemble the demand review pack.** Decisions needed with options; plan marked PENDING HUMAN APPROVAL. Skill: `sop-consensus-planning`.
6. **Independent check.** Use the scm-verifier agent or a second model to check numbers and labels before the meeting. Skill: `scm-ai-evaluation-roi`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Approving the consensus plan | Demand review (VP Supply Chain) |
| Publishing to supply and finance | Demand planner after approval |
| Escalating capacity gaps | S&OP lead |

## Output

Demand review pack: decisions, plan vs capacity, override log, FVA.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

The pack is ready for the meeting; nothing is published.
