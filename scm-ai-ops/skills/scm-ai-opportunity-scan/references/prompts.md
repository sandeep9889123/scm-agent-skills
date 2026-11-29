# Prompt cards: SCM AI Strategy and Opportunity Scan

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `scm-ai-opportunity-scan` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Opportunity scan

When: AI strategy kickoff

```text
Using the workflow library, decompose freight invoice audit, shipment exceptions and supplier invoice matching into steps, find the bottleneck in each, match AI patterns, and place the use cases on a value-readiness matrix with governance gates.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Vendor list review

When: Evaluating a vendor pitch

```text
A vendor proposes these 12 AI use cases for our supply chain. Map each to a workflow step and pattern, state the evaluation requirement, and mark which claims lack a baseline.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Leadership one-pager

When: Explaining AI options

```text
Write a one-page summary of where AI fits in our procurement, planning, logistics and warehousing workflows, by autonomy level, with what must be true before each pilot.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
