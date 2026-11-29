# Prompt cards: Inventory Policy and Optimization

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `inventory-optimization` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Policy reset

When: Annual parameter review

```text
For the attached SKU table, compute ABC/XYZ classes, EOQ, safety stock and reorder point at the service level in each row. Show total average inventory value and holding cost, then the 5 SKUs whose safety stock is most sensitive to a 20% increase in lead time.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Working-capital release

When: Inventory reduction target

```text
We need to release working capital without hurting A-item service. Using these parameters, compare current safety stock with a policy of 98% for A, 95% for B, 90% for C. Quantify the inventory value change as an ESTIMATE and list the risks.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Stock-out diagnosis

When: Recurring stock-outs on a few SKUs

```text
These SKUs stocked out repeatedly last quarter. Using demand, lead-time and order history, determine whether the cause is safety stock, order quantity, lead-time variability or forecast bias. Show the evidence for each conclusion.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
