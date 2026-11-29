# SCM Risk and Market Intelligence (`scm-risk-intelligence`)

Supplier risk monitoring and cited commodity and supply market briefs.

## Skills

| Skill | What it does | Script | Connector tool |
|---|---|---|---|
| [`supplier-risk-monitoring`](skills/supplier-risk-monitoring/SKILL.md) | Maintain a supplier risk register: score suppliers on country, financial, delivery, cyber, ESG and dependency risk, rank them by spend exposure, find single-source and concentrated categories, watch for new risk signals, and draft mitigation options with costs | supplier_risk.py | supplier_risk_register |
| [`market-intelligence-brief`](skills/market-intelligence-brief/SKILL.md) | Produce a cited supply market and commodity brief: index trends and volatility, cost impact on your categories, capacity and supplier landscape, trade and policy changes, and negotiation implications, with a date on every number | commodity_tracker.py | commodity_tracker |

## Commands (workflows)

| Command | Workflow | Purpose |
|---|---|---|
| [`/supplier-risk-review`](commands/supplier-risk-review.md) | gap fill | Refresh the supplier risk register with market signals and mitigation options |
| [`/market-brief`](commands/market-brief.md) | gap fill | Write a cited supply market and commodity brief for a category |

## Agents

- [`supplier-risk-analyst`](agents/supplier-risk-analyst.md): Specialist for supplier risk registers and cited market intelligence. Drafts only.

## Install

See the repository [INSTALL guide](../docs/INSTALL.md). Every skill folder is self-contained and follows the open Agent Skills format (SKILL.md plus scripts, references, assets and evals).

## Governance

Skills analyze and draft. They never execute purchases, payments, awards, bookings, adjustments or customer messages; drafts carry `STATUS: PENDING HUMAN APPROVAL`. See [GOVERNANCE](../docs/GOVERNANCE.md).
