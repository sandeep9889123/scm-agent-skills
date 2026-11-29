# Prompt cards: Order Promising and Exception Handling

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `order-exception-management` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Shortage allocation

When: Not enough stock

```text
Allocate available stock to these orders by priority then requested date. Show each order as full, inbound cover, partial or backorder, and the unit fill rate. List options for the partial and backordered orders.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Promise-date recovery

When: Many orders at risk

```text
For backordered orders in this data, propose new promise dates from the next inbound receipts and show which customers get a later date under the current allocation policy versus a fair-share policy.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Customer message

When: Partial shipment

```text
Draft a message offering this customer a partial shipment now and the balance on the next inbound date, with the facts from the data and no promises beyond them.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
