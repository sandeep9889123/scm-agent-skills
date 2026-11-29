# Prompt cards: Supply Chain Analytics and KPI Reporting

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `scm-kpi-reporting` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Monthly KPI pack

When: Operations review

```text
Compute line fill, order-level OTIF and perfect order from these order lines, and turns, DIO, DSO, DPO and cash-to-cash from the finance inputs. Print the definitions next to the numbers.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. OTIF driver tree

When: OTIF dropped

```text
OTIF fell this month. Break it into on-time and in-full, then by site, carrier and customer from this data, and show which branch explains most of the drop.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Board narrative

When: Quarterly board pack

```text
Draft a half-page narrative on supply chain performance from these KPIs: what changed, the evidence for why, what we do not know yet, and decisions needed. Draft for the KPI owner.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
