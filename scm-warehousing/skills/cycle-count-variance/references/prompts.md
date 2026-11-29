# Prompt cards: Cycle Count and Variance Resolution

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `cycle-count-variance` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Count results review

When: After a count cycle

```text
Analyze these cycle counts with tolerances A 0%, B 2%, C 5% and an approval threshold of 500 in value. Give IRA, net and absolute variance value, recounts needed and adjustments needing approval.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Root cause research

When: Repeated variances

```text
For these variance SKUs, review the transaction history and propose the most likely cause per SKU (receiving, picking, unit of measure, location moves, theft), with the evidence and how to confirm it.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Count program design

When: Setting up cycle counting

```text
Design a cycle count plan for these items by ABC class: frequency, counts per working day, triggers for unscheduled counts, and how recounts and approvals work.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
