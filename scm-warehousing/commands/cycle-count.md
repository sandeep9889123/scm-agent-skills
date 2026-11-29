---
description: "Analyze cycle counts, call recounts and prepare adjustments for approval (WF-0045)"
argument-hint: "<count results>"
---

# /cycle-count

Keep inventory records accurate and fix the process behind the errors.

Workflow: WF-0045 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/cycle-count <count results>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Analyze variances.** Run the cycle count analysis with tolerances by class. Skill: `cycle-count-variance`.
2. **Call recounts and research causes.** Transactions behind each variance. Skill: `cycle-count-variance`.
3. **Prepare adjustments.** Above threshold need inventory manager and finance. Skill: `cycle-count-variance`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Adjustments | Inventory manager and finance above threshold |

## Output

Variance report, recount list and adjustment proposals.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

No adjustment is posted; causes have evidence.
