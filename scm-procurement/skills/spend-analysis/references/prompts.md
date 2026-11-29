# Prompt cards: Spend Analysis and Savings Sizing

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `spend-analysis` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. First spend cube

When: New program kickoff

```text
Build a spend cube from these AP lines: classify categories, show Pareto (how many suppliers make 80% of spend), supplier count and top-supplier share per category, tail spend and off-PO share. Size consolidation, tail and compliance levers as low-high ranges with the assumption rates visible.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Supplier normalization

When: Messy vendor names

```text
Find supplier names in this list that are likely the same legal entity or part of the same group. For each proposed merge give the evidence and a confidence level. Do not merge without evidence.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Category deep dive

When: Preparing a category strategy

```text
For the Packaging category in this data, show spend by supplier and business unit, price variation for comparable items, and the three most plausible savings levers with ranges and the evidence needed to validate each.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
