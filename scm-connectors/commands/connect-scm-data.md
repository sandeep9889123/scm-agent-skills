---
description: "Set up the free local SCM connector and validate your data exports"
argument-hint: "<your AI tool and data source>"
---

# /connect-scm-data

Get real numbers into the skills without giving an AI system the keys to production.

## Invocation

```
/connect-scm-data <your AI tool and data source>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Choose the path.** Paste, stdio connector or HTTP for ChatGPT. Skill: `scm-connector-setup`.
2. **Validate exports against contracts.** Run the validator. Skill: `scm-connector-setup`.
3. **Start and test the connector.** Self-test and a known-answer test. Skill: `scm-connector-setup`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Real company data | Data owner and IT security |
| Tunnels | IT security |

## Output

Set-up summary and validation results.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Known-answer test passed; read-only confirmed.
