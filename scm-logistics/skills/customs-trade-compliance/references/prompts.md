# Prompt cards: Customs and Trade Compliance Pre-Check

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `customs-trade-compliance` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Pre-filing check

When: Before sending to the broker

```text
Check these commercial invoice lines for HS code format, Incoterms 2020 validity, ISO country and currency codes, positive values and quantities, vague descriptions and missing screening. Give each shipment a readiness status and list fixes.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Description rewrite

When: Vague descriptions

```text
Rewrite these product descriptions so a broker can classify them: material, function, model and use. Do not propose HS codes; list what you still need to know.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Hold investigation

When: Shipment held at customs

```text
This shipment was held with the reason given. Using the documents provided, list the most likely document issues, what evidence would confirm each, and the questions for the broker.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
