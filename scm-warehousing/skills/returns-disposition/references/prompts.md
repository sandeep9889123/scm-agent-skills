# Prompt cards: Returns Triage and Disposition

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `returns-disposition` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Daily triage

When: Returns received today

```text
Assign a disposition to each return (restock if new within 30 days, open box if opened, RTV if defective and eligible, otherwise liquidate or scrap) and estimate recovery value with the rates stated. Summarize by disposition.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Reason analysis

When: Monthly review

```text
From these returns, which SKUs and reasons drive the most returns and lost value? Separate product, listing, packaging and carrier causes as hypotheses with evidence.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. RTV claim pack

When: Defective items

```text
Draft return-to-vendor claims for defective items eligible for RTV in this data, grouped by vendor, with the evidence each claim needs.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
