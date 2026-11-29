# Prompt cards: Demand Forecasting and Forecast Value Added

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `demand-forecasting` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Accuracy review

When: Monthly review of forecast quality

```text
Analyze the attached history (sku, period, actual, forecast) at lag-1. Report portfolio WAPE, bias % and FVA versus a naive last-period forecast. Then list SKUs that are biased (|tracking signal| > 4), have WAPE above 30%, or have negative FVA. For each, give the most likely cause and the evidence for it.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Override audit

When: Checking whether human overrides help

```text
Here are statistical forecasts, final forecasts after sales overrides, and actuals. Compute FVA of the override step per product family. Which overrides consistently made accuracy worse? Present a table and draft an override policy for the demand review to decide on.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Intermittent demand triage

When: SKUs with many zero periods

```text
Identify SKUs with intermittent demand (more than 30% zero periods) in this history. Explain why MAPE misleads for them, compute WAPE, and list forecasting approaches worth testing (for example Croston-type methods or temporal aggregation) as options with the test that would choose between them.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
