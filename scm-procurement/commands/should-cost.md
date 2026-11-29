---
description: "Build a should-cost and TCO comparison to prepare a negotiation or sourcing decision"
argument-hint: "<BOM, quote, sourcing options>"
---

# /should-cost

Replace 'the quote feels high' with a defensible cost build-up and landed-cost comparison.

## Invocation

```
/should-cost <BOM, quote, sourcing options>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Get current material indices.** Cited and dated index movements. Skill: `market-intelligence-brief`.
2. **Build the should-cost.** Materials, conversion, overhead, SG&A, margin as ranges. Skill: `should-cost-tco`.
3. **Compare options on TCO.** Freight, duty from verified rates, carrying and quality cost. Skill: `should-cost-tco`.
4. **Draft the negotiation brief.** Asks tied to cost drivers, for the negotiator. Skill: `should-cost-tco`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Sharing models with suppliers | Category manager |
| Changing source | Sourcing board |

## Output

Should-cost and TCO report with negotiation brief draft.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every rate has a source and date or is labelled ASSUMPTION.
