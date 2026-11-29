# SCM Procurement (`scm-procurement`)

Spend analysis, should-cost and TCO, sourcing events, supplier onboarding, scorecards, P2P compliance and three-way match.

## Skills

| Skill | What it does | Script | Connector tool |
|---|---|---|---|
| [`spend-analysis`](skills/spend-analysis/SKILL.md) | Build a spend cube from AP or PO lines: normalize supplier names, classify categories, find Pareto concentration, supplier fragmentation, tail spend and off-PO buying, and size savings levers as ranges without double counting | spend_cube.py | spend_cube |
| [`should-cost-tco`](skills/should-cost-tco/SKILL.md) | Build a should-cost model from materials, conversion, overhead, SG&A and margin, quantify the gap to a supplier quote, and compare sourcing options on total cost of ownership including freight, duty, pipeline inventory and quality cost | should_cost.py | should_cost and tco_compare |
| [`sourcing-event-evaluation`](skills/sourcing-event-evaluation/SKILL.md) | Run a sourcing event from requirements to award recommendation: fix evaluation criteria and weights before bids open, prequalify suppliers, normalize bids, score commercial and technical responses, test weight sensitivity, decide between negotiation and auction, and draft the award recommendation for approval | bid_evaluation.py | bid_evaluation |
| [`supplier-onboarding-due-diligence`](skills/supplier-onboarding-due-diligence/SKILL.md) | Prepare supplier onboarding and periodic due diligence: tier the supplier, collect documents, screen sanctions, ownership and adverse media, assess financial, security, privacy and ESG risk by tier, and assemble a decision file for the approver | onboarding_check.py | supplier_onboarding_check |
| [`supplier-performance-scorecard`](skills/supplier-performance-scorecard/SKILL.md) | Measure supplier performance from delivery, quality and invoice data: on-time, in-full, OTIF, PPM, price variance and a weighted score with tiers, then prepare the quarterly business review and corrective-action drafts | supplier_scorecard.py | supplier_scorecard |
| [`requisition-to-po-compliance`](skills/requisition-to-po-compliance/SKILL.md) | Check requisitions and purchase orders against buying policy: delegation of authority, split purchases, off-contract (maverick) buying, catalog and contract use, and route exceptions to the right owner | po_policy_check.py | po_policy_check |
| [`invoice-three-way-match`](skills/invoice-three-way-match/SKILL.md) | Match supplier invoices to purchase orders and goods receipts within tolerance, screen for duplicates and bank-detail changes, route exceptions to the right owner, and prepare the payment proposal for approval | three_way_match.py | three_way_match |

## Commands (workflows)

| Command | Workflow | Purpose |
|---|---|---|
| [`/spend-analysis`](commands/spend-analysis.md) | gap fill | Build a spend cube, find concentration, tail and off-PO spend, and size savings ranges |
| [`/should-cost`](commands/should-cost.md) | gap fill | Build a should-cost and TCO comparison to prepare a negotiation or sourcing decision |
| [`/sourcing-event`](commands/sourcing-event.md) | WF-0097 | Run a sourcing event (WF-0097) from requirements to a draft award recommendation |
| [`/onboard-supplier`](commands/onboard-supplier.md) | WF-0098 | Assemble a supplier onboarding or reassessment decision file (WF-0098) |
| [`/supplier-qbr`](commands/supplier-qbr.md) | gap fill | Prepare a supplier quarterly business review with scorecard, risks and improvement plan |
| [`/p2p-compliance`](commands/p2p-compliance.md) | gap fill | Check requisitions and POs against buying policy and draft fixes |
| [`/invoice-match`](commands/invoice-match.md) | WF-0091 | Work the AP exception queue: three-way match, duplicates and payment proposal (WF-0091) |

## Agents

- [`procurement-analyst`](agents/procurement-analyst.md): Specialist for spend analysis, sourcing evaluation, supplier onboarding files, scorecards, P2P compliance and invoice matching. Drafts only.

## Install

See the repository [INSTALL guide](../docs/INSTALL.md). Every skill folder is self-contained and follows the open Agent Skills format (SKILL.md plus scripts, references, assets and evals).

## Governance

Skills analyze and draft. They never execute purchases, payments, awards, bookings, adjustments or customer messages; drafts carry `STATUS: PENDING HUMAN APPROVAL`. See [GOVERNANCE](../docs/GOVERNANCE.md).
