# Prompt cards: SCM Agent and Multi-Agent System Design

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `scm-agent-design` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Agent spec

When: Designing a new agent

```text
Design an agent for freight invoice audit (WF-0042): decide if an agent is needed, choose an architecture from AP1 to AP9, list tools with read or write scope, approval gates, prompt-injection defenses for carrier documents, evaluation plan and rollback. Use the agent spec template.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Multi-agent control tower

When: Cross-functional design

```text
Design a supervisor-with-specialists system (AP4) for a daily supply chain control tower covering demand, supply, logistics and warehouse exceptions. Define each specialist's tools and permissions, hand-off checkpoints and the verifier.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Design review

When: Reviewing a vendor design

```text
Review this agent design for safety: which actions lack approval gates, which tools are broader than needed, how untrusted content is handled, and what evaluation is missing. List findings by severity.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
