---
description: "Write a cited supply market and commodity brief for a category"
argument-hint: "<category, index data, question>"
---

# /market-brief

Give category managers a dated, sourced view of the market they buy in.

## Invocation

```
/market-brief <category, index data, question>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Frame the decision.** What the brief supports. Skill: `market-intelligence-brief`.
2. **Compute index movements and cost impact.** Run the commodity tracker. Skill: `market-intelligence-brief`.
3. **Write the brief.** Sources dated; what would change the view. Skill: `market-intelligence-brief`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Hedging or accepting price changes | Treasury and category manager |

## Output

Market brief.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every number is sourced and dated or marked UNKNOWN.
