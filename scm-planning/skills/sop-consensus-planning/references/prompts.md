# Prompt cards: S&OP Consensus Demand Review

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `sop-consensus-planning` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Demand review pack

When: Before the monthly meeting

```text
Using this plan table, prepare the consensus demand review pack: decisions needed, capacity gaps by period, undocumented overrides above 10%, and the largest disagreements between statistical, sales and marketing inputs. Keep the plan as a draft pending approval.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Override evidence check

When: Override discipline audit

```text
For each override in this log, classify the evidence as documented (signed promotion, customer forecast), weak, or missing. Show what the plan would be with only documented overrides.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Consensus value added

When: Quarterly process health check

```text
With statistical forecasts, consensus forecasts and actuals for closed periods, compute WAPE for each and the FVA of the consensus step by family. Where consensus destroyed value, list the overrides that drove it.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
