---
description: "Pre-check customs documents before broker submission"
argument-hint: "<commercial invoice lines>"
---

# /trade-precheck

Catch document errors that cause customs holds before the broker sees the file.

## Invocation

```
/trade-precheck <commercial invoice lines>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Check lines.** Run the trade document check. Skill: `customs-trade-compliance`.
2. **Improve descriptions and list broker questions.** No invented HS codes or duty rates. Skill: `customs-trade-compliance`.
3. **Prepare the broker pack.** Readiness per shipment. Skill: `customs-trade-compliance`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Classification and filing | Licensed broker or trade compliance officer |

## Output

Pre-check report and broker questions.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every line is ready or has a named fix.
