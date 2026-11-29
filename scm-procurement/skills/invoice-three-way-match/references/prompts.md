# Prompt cards: Supplier Invoice Three-Way Match

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `invoice-three-way-match` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Exception queue triage

When: Daily AP work

```text
Match these invoice lines to PO and receipt with a 2% price tolerance and zero quantity tolerance. Give each line a status, the exception value and who should resolve it, and list duplicate suspects.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Duplicate payment audit

When: Quarterly audit

```text
Search these paid invoices for likely duplicates: same supplier and invoice number, near-identical numbers (suffixes, transposed digits), or same date and amount. Rank by amount at risk with the evidence.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Supplier query reply

When: Supplier asks about payment

```text
Draft a reply to the supplier about invoice INV-3 using only the status facts in this data: what is blocking it, what we need from whom, and no promise of a payment date unless the data shows one.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
