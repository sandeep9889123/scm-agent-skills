# Prompt cards: Wave Planning, Picking and Shipping

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `wave-pick-ship-planning` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Shift plan

When: Start of shift

```text
Plan waves for these orders starting 08:00 with 3 pickers at 50 lines per hour each, max 200 lines per wave and a 30 minute pack buffer. Show each wave's ready time against its cut-off and list orders at risk.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Cut-off recovery

When: Orders will miss the truck

```text
Wave 2 will miss its cut-off by about 16 minutes. List recovery options (extra pickers, splitting the wave, moving low-priority orders, asking the carrier for a later pickup) with what each costs and needs.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Labor sizing

When: Peak day

```text
How many pickers do we need for these orders so every wave is ready at least 30 minutes before its cut-off? Show the calculation.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
