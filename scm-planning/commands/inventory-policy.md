---
description: "Recompute inventory policy (ABC/XYZ, EOQ, safety stock, reorder points) and draft parameter changes"
argument-hint: "<SKU parameter table or scope>"
---

# /inventory-policy

Give each SKU an explainable inventory policy and show the working-capital and service trade-off.

## Invocation

```
/inventory-policy <SKU parameter table or scope>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Agree the service objective.** Cycle service level or fill rate, targets by segment. Skill: `inventory-optimization`.
2. **Check variability inputs.** Prefer forecast error from the demand review over raw demand variability. Skill: `demand-forecasting`.
3. **Compute policy.** Run the inventory policy script or the inventory_policy connector tool. Skill: `inventory-optimization`.
4. **Stress test and draft changes.** Lead time and variability stress; pilot scope; approvers. Skill: `inventory-optimization`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| ERP parameter changes | Supply or inventory planning manager |
| Service target changes | Supply chain director with commercial owner |

## Output

Inventory policy report with a change list pending approval.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every parameter change has a pilot scope and an approver.
