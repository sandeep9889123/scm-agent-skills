# Prompt cards: Dock Appointment, Receiving and Putaway Control

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `receiving-putaway-control` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Daily receiving review

When: End of shift

```text
Reconcile these receipts against ASN quantities with zero tolerance: overages, shortages, damage, shelf life under 90 days as of today, missing lots, and dock-to-stock hours. Route each issue to buyer, supplier or quality.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Supplier receiving accuracy

When: Monthly supplier review

```text
From this month's receipts, compute ASN accuracy by supplier (lines received exactly as advised) and list the suppliers with the most shortages and damage, with evidence for the buyer.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Dock bottleneck

When: Trucks waiting

```text
Using arrival and putaway times, find when dock-to-stock is slowest (by hour, door or supplier) and list likely causes as hypotheses to check.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
