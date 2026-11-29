# Prompt cards: Supplier Performance Scorecard and Business Review

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `supplier-performance-scorecard` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. QBR pack

When: Quarterly business review

```text
Build the QBR pack for this supplier: OTIF, PPM and price variance this quarter versus last, top causes of late and short deliveries, and a draft improvement plan with dates for discussion.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Scorecard refresh

When: Monthly scorecard

```text
Compute on-time, in-full, OTIF, PPM and price variance for each supplier in this delivery data with 1 grace day, then a weighted score (OTIF 50, quality 30, price 20) and tiers. Show the definitions at the top.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Corrective action draft

When: Quality escape

```text
Draft an 8D corrective action request for this supplier based on the rejected lots listed, with containment, root cause questions and verification steps, for the category manager to review.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
