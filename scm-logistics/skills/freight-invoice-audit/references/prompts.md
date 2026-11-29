# Prompt cards: Freight Invoice Audit and Payment

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `freight-invoice-audit` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Weekly audit

When: Batch of freight invoices

```text
Re-rate these freight invoices against the contract table, with a 2% tolerance. For each give expected charge, variance, status, flags (unapproved accessorial, missing POD, duplicate) and a next step. Total the candidate overcharge.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Dispute pack

When: Carrier overbilled

```text
Draft dispute notes for the invoices marked VARIANCE or DUPLICATE, each citing the contract rate, the expected charge, the billed charge and the evidence. Keep them as drafts for approval.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Accessorial pattern check

When: Recurring extra charges

```text
Across these invoices, which carriers bill accessorials not in their contract most often and how much? Show the pattern and the evidence a carrier manager would need for the next review.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
