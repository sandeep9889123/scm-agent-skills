---
description: "Build a spend cube, find concentration, tail and off-PO spend, and size savings ranges"
argument-hint: "<AP or PO lines>"
---

# /spend-analysis

Show where the money goes and which savings levers are plausible, as ranges on visible assumptions.

## Invocation

```
/spend-analysis <AP or PO lines>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Fix scope and reconcile totals.** Period, basis, exclusions. Skill: `spend-analysis`.
2. **Normalize suppliers and classify.** Evidence for merges; unclassified share reported. Skill: `spend-analysis`.
3. **Build the cube and size levers.** Run the spend cube script or connector tool. Skill: `spend-analysis`.
4. **Add supplier risk for the top suppliers.** Optional: risk view of the Pareto suppliers. Skill: `supplier-risk-monitoring`.
5. **Rank opportunities and plan validation.** Owners per category. Skill: `spend-analysis`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Supplier contact or sourcing launch | Category manager |
| Savings targets to finance | CPO and finance business partner |

## Output

Spend cube report with opportunity ranges and validation plan.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every savings figure is a range with a named validator.
