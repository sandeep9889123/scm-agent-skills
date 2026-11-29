# Prompt cards: Shipment Exception Detection and Resolution

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `shipment-exception-management` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Morning triage

When: Daily control tower

```text
As of 09:00 today, triage these shipments: delay versus plan, hours since last tracking event, holds, and severity by customer priority. List the critical and high ones first with a next step for each.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Recovery options

When: A key shipment is late

```text
Shipment SH-101 for a priority-1 customer is 30 hours late. Lay out reroute, expedite and reschedule options with cost and expected arrival as estimates, and what the coordinator needs to confirm before choosing.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Customer notice draft

When: Informing a customer

```text
Draft a short, factual delay notice for this customer: what we know, what we are doing, when the next update will come. Do not state a cause that is not confirmed.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
