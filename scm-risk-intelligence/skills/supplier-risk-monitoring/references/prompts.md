# Prompt cards: Supplier Risk Monitoring

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `supplier-risk-monitoring` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Quarterly register

When: Risk review

```text
Score these suppliers on country, financial, delivery, cyber, ESG and dependency risk with the stated weights, rank by spend exposure, and show single-source spend and category HHI. List the top drivers for each high-risk supplier.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Disruption check

When: A news event

```text
A flood is reported near this supplier's main plant. Using our register and any cited sources you can access, assess exposure: parts affected, inventory cover, alternatives, and questions to ask the supplier today.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Mitigation options

When: High-risk single source

```text
For this single-source, high-risk supplier, draft mitigation options (qualify a second source, buffer stock, contract clauses, monitoring) with cost and time estimates and what each would reduce.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
