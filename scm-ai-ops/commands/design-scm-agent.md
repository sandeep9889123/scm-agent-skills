---
description: "Design an AI agent or multi-agent system for an SCM workflow with gates and evaluation"
argument-hint: "<workflow and systems>"
---

# /design-scm-agent

Produce an agent specification an engineer can build and a risk owner can approve.

## Invocation

```
/design-scm-agent <workflow and systems>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Decide whether an agent is needed.** Simpler options first. Skill: `scm-agent-design`.
2. **Choose architecture, tools and gates.** AP1 to AP9; least privilege. Skill: `scm-agent-design`.
3. **Plan evaluation and ROI.** Golden set, thresholds, cost per successful task. Skill: `scm-ai-evaluation-roi`.
4. **Write the specification.** Template from the agent design skill. Skill: `scm-agent-design`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Production deployment | AI governance board |
| Write tools | System owner and security |

## Output

Agent specification.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every write action is gated and every risk has a control.
