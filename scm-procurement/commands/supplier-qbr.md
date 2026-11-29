---
description: "Prepare a supplier quarterly business review with scorecard, risks and improvement plan"
argument-hint: "<supplier and delivery data>"
---

# /supplier-qbr

Give both sides one agreed set of numbers and a concrete improvement plan.

## Invocation

```
/supplier-qbr <supplier and delivery data>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Agree definitions.** Date basis, grace, tolerance. Skill: `supplier-performance-scorecard`.
2. **Compute the scorecard.** OTIF, PPM, price variance, score. Skill: `supplier-performance-scorecard`.
3. **Add the risk view.** Current risk tier and drivers. Skill: `supplier-risk-monitoring`.
4. **Draft the QBR pack and corrective actions.** For the category manager. Skill: `supplier-performance-scorecard`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Sharing scores | Category manager |
| Corrective actions or penalties | Category manager with contract owner |

## Output

QBR pack draft.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Each issue has a cause hypothesis, an owner and a date.
