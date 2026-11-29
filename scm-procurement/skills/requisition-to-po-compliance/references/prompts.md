# Prompt cards: Requisition-to-PO Compliance

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `requisition-to-po-compliance` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Compliance sweep

When: Quarterly review

```text
Check these requisitions against our authority matrix (L1 5,000, L2 25,000, L3 100,000): under-approved items, possible split purchases within 7 days, and off-contract buying where a contract supplier exists. Summarize compliance % and off-contract spend.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Maverick root cause

When: Off-contract spend is growing

```text
For off-contract requisitions in this data, group by category and requester and look for patterns that suggest catalog gaps, slow approvals or urgent buying. Show the evidence and draft fixes for the policy owner.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Approval routing design

When: Redesigning workflow

```text
Propose an approval routing for these categories that keeps control but reduces cycle time: thresholds, catalog auto-approval and exception routing. Present it as options with trade-offs.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
