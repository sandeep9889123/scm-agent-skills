# Prompt cards: Sourcing Event and Supplier Selection

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `sourcing-event-evaluation` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Bid normalization

When: Non-standard responses

```text
Normalize these bids to a common basis: same scope, currency, incoterm, payment terms and volume. List every adjustment and its effect on price, then score them with the weights fixed in the RFP.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Award paper

When: Preparing for the sourcing board

```text
Draft an award recommendation from this evaluation: ranking, lead margin, whether the leader survives +/-10 point weight shifts, budget status, key risks and conditions. Mark it pending approval and name the approver from our authority matrix.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Negotiate or auction

When: Choosing the event type

```text
Given these qualified bidders, spec standardization and switching costs, lay out the case for a negotiation versus a reverse auction, with the risks of each, for the sourcing board to decide.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
