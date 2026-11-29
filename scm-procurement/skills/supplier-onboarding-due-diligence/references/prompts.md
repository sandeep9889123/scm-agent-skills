# Prompt cards: Supplier Onboarding and Risk Due Diligence

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `supplier-onboarding-due-diligence` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Decision file

When: New supplier request

```text
Assemble the due-diligence decision file for this supplier: tier, documents received and their dates, screening results, financial, security, privacy and ESG findings, gaps, and the decision options with evidence. Do not approve; name the approver.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Document extraction check

When: Certificates and insurance

```text
Extract the certificate number, issuer, scope and expiry date from these documents into a table. Mark each field as read from the document or UNKNOWN, and flag anything expiring within 30 days.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Reassessment sweep

When: Periodic review

```text
From this supplier register, list suppliers whose reassessment is overdue or due within 60 days, whose certificates expire soon, or whose tier changed. Draft the document requests for review before sending.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
