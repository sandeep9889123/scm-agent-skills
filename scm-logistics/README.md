# SCM Logistics (`scm-logistics`)

Carrier selection, freight audit, shipment exceptions, customs pre-checks and order exception handling.

## Skills

| Skill | What it does | Script | Connector tool |
|---|---|---|---|
| [`carrier-selection-planning`](skills/carrier-selection-planning/SKILL.md) | Plan transport by lane: compare carrier rates, minimum charges, transit times and on-time performance, pick the lowest-cost carrier that meets service constraints, flag shipments with no eligible carrier, test LTL versus FTL, and prepare tenders and routing-guide updates | carrier_selection.py | carrier_selection |
| [`freight-invoice-audit`](skills/freight-invoice-audit/SKILL.md) | Audit carrier freight invoices: match to shipment and proof of delivery, re-rate against contract, check fuel and accessorials, detect duplicates, and draft disputes and the payment file for approval | freight_audit.py | freight_audit |
| [`shipment-exception-management`](skills/shipment-exception-management/SKILL.md) | Run control-tower triage: detect late, stalled and held shipments, rank them by customer priority, delay and value, confirm the cause with the carrier, prepare costed recovery options, and draft customer notices | shipment_exceptions.py | shipment_exceptions |
| [`customs-trade-compliance`](skills/customs-trade-compliance/SKILL.md) | Prepare cross-border shipments for broker review: check commercial invoice and packing list lines for HS code format, Incoterms 2020, origin, currency, value, quantity and description quality, confirm restricted-party screening, and estimate duty only from verified tariff rates | trade_doc_check.py | trade_doc_check |
| [`order-exception-management`](skills/order-exception-management/SKILL.md) | Triage customer order exceptions: compute available-to-promise, allocate scarce stock by an explicit policy, identify orders covered by inbound supply, partial fills and backorders, and draft options and customer messages | order_exceptions.py | order_exceptions |

## Commands (workflows)

| Command | Workflow | Purpose |
|---|---|---|
| [`/carrier-plan`](commands/carrier-plan.md) | gap fill | Plan carrier and mode per shipment under transit and service constraints |
| [`/freight-audit`](commands/freight-audit.md) | WF-0042 | Audit freight invoices against contract and draft disputes and the payment list (WF-0042) |
| [`/shipment-exceptions`](commands/shipment-exceptions.md) | WF-0043 | Triage late, stalled and held shipments and prepare recovery options (WF-0043) |
| [`/trade-precheck`](commands/trade-precheck.md) | gap fill | Pre-check customs documents before broker submission |
| [`/order-exceptions`](commands/order-exceptions.md) | gap fill | Triage order exceptions with ATP, allocation policy and customer options |

## Agents

- [`logistics-control-tower`](agents/logistics-control-tower.md): Specialist for carrier planning, freight audit, shipment exceptions, customs pre-checks and order exceptions. Drafts only.

## Install

See the repository [INSTALL guide](../docs/INSTALL.md). Every skill folder is self-contained and follows the open Agent Skills format (SKILL.md plus scripts, references, assets and evals).

## Governance

Skills analyze and draft. They never execute purchases, payments, awards, bookings, adjustments or customer messages; drafts carry `STATUS: PENDING HUMAN APPROVAL`. See [GOVERNANCE](../docs/GOVERNANCE.md).
