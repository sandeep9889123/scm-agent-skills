---
description: "Plan carrier and mode per shipment under transit and service constraints"
argument-hint: "<shipments and lane rates>"
---

# /carrier-plan

Make each routing decision explainable in cost and service terms.

## Invocation

```
/carrier-plan <shipments and lane rates>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Set constraints.** Transit, on-time threshold, special handling. Skill: `carrier-selection-planning`.
2. **Select carriers.** Run carrier selection; show runner-up and premium. Skill: `carrier-selection-planning`.
3. **Find consolidation and mode shifts.** Break-even math. Skill: `carrier-selection-planning`.
4. **Draft tenders.** For planner approval. Skill: `carrier-selection-planning`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Tendering and booking | Transportation planner |
| Routing guide changes | Transportation manager |

## Output

Shipment plan with exceptions and tender drafts.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

No-eligible shipments have options for the planner.
