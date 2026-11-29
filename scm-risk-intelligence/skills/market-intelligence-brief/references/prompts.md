# Prompt cards: Supply Market and Commodity Intelligence Brief

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `market-intelligence-brief` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Commodity brief

When: Monthly category update

```text
Using this index series (cite the source), compute month-on-month, 3-month and year-on-year change and volatility for each commodity, then the cost impact on our category using these cost shares. Write a one-page brief with dated sources and what would change the view.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Price increase response

When: Supplier asks for more

```text
A supplier requests a 6% increase citing steel. Using the cited steel index and a 35% steel cost share, compute the justified change and draft negotiation points for the category manager.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Market scan

When: New category strategy

```text
Research the supply market for this category with cited, dated sources: main suppliers and their share where public, capacity changes, trade measures in effect, and price drivers. Mark anything you could not verify as UNKNOWN.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
