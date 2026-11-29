# Prompt cards: Carrier Selection and Transport Planning

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `carrier-selection-planning` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Daily load plan

When: Planning today's shipments

```text
For these shipments and lane rates, pick the lowest-cost carrier that meets each shipment's max transit days and at least 90% on-time. Show the runner-up, the premium paid versus the cheapest option, and any shipment with no eligible carrier.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Mode shift scan

When: Reducing freight spend

```text
Using these LTL and FTL rates and last month's shipments, find lanes and days where consolidating LTL shipments into FTL would have been cheaper. Show the break-even weight per lane.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Freight bid prep

When: Annual carrier bid

```text
Summarize lane volumes, current cost per kg, transit needs and carrier performance from this data into a bid package outline, and list the questions carriers must answer. Draft only.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
