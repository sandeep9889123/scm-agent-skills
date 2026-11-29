# Prompt cards: Should-Cost Modeling and Total Cost of Ownership

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `should-cost-tco` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Quote challenge

When: A quote looks high

```text
Build a should-cost for this part from the BOM and process steps. Use the cited material index and labor rates, show overhead, SG&A and margin as ranges, and explain the gap to the quoted price with the top three drivers.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Nearshoring TCO

When: Comparing source countries

```text
Compare these three sourcing options on total cost of ownership per unit and per year: price, freight, duty, pipeline inventory carrying cost for the lead time, and quality cost. Show where the cheapest price is not the cheapest TCO.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Price increase response

When: Supplier requests an increase

```text
The supplier asks for a 7% increase citing aluminum. Using the cost build-up and the index movement, compute the justified increase if aluminum is 35% of cost, and draft talking points for the negotiator.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
