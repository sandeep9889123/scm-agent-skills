---
description: "Assign return dispositions, estimate recovery and analyze reasons"
argument-hint: "<returns data>"
---

# /returns-triage

Recover the most value from returns and feed reasons back to prevention.

## Invocation

```
/returns-triage <returns data>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Assign dispositions.** Run returns triage with stated recovery rates. Skill: `returns-disposition`.
2. **Analyze reasons.** Repeat SKUs and reasons. Skill: `returns-disposition`.
3. **Draft claims and fixes.** RTV claims and listing or packaging fixes. Skill: `returns-disposition`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Refunds | Customer service |
| Scrap and write-offs | Finance |

## Output

Returns triage report with drafts.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Recovery rates are labelled and repeat SKUs flagged.
