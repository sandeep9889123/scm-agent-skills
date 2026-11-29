# SCM Warehousing (`scm-warehousing`)

Receiving and putaway, cycle counts, wave planning and returns disposition.

## Skills

| Skill | What it does | Script | Connector tool |
|---|---|---|---|
| [`receiving-putaway-control`](skills/receiving-putaway-control/SKILL.md) | Control inbound receiving: reconcile ASN or PO quantities with what arrived, record overages, shortages and damage, place quality holds for damage or short shelf life, measure dock-to-stock time, and route discrepancies to buyers, suppliers or quality | asn_reconcile.py | receiving_reconcile |
| [`cycle-count-variance`](skills/cycle-count-variance/SKILL.md) | Keep inventory records accurate without full shutdown counts: plan counts by ABC class, analyze variances against tolerance, compute inventory record accuracy, call recounts, research root causes in transactions, and prepare adjustments for approval | cycle_count.py | cycle_count_variance |
| [`wave-pick-ship-planning`](skills/wave-pick-ship-planning/SKILL.md) | Plan outbound work against carrier cut-offs: group orders into waves by cut-off and zone, size waves to labor capacity, schedule pick and pack, flag orders at risk of missing the truck, and prepare short-resolution and escalation options | wave_planner.py | wave_plan |
| [`returns-disposition`](skills/returns-disposition/SKILL.md) | Triage returned goods: apply disposition rules (restock, open box, return to vendor, liquidate, scrap), estimate recovery value, analyze return reasons by SKU, and draft vendor claims and process fixes | returns_triage.py | returns_triage |

## Commands (workflows)

| Command | Workflow | Purpose |
|---|---|---|
| [`/receive-putaway`](commands/receive-putaway.md) | WF-0044 | Reconcile receipts, place quality holds and route discrepancies (WF-0044) |
| [`/cycle-count`](commands/cycle-count.md) | WF-0045 | Analyze cycle counts, call recounts and prepare adjustments for approval (WF-0045) |
| [`/wave-plan`](commands/wave-plan.md) | WF-0046 | Plan waves against carrier cut-offs and flag orders at risk (WF-0046) |
| [`/returns-triage`](commands/returns-triage.md) | gap fill | Assign return dispositions, estimate recovery and analyze reasons |

## Agents

- [`warehouse-ops-analyst`](agents/warehouse-ops-analyst.md): Specialist for receiving, cycle counts, wave planning and returns. Drafts only.

## Install

See the repository [INSTALL guide](../docs/INSTALL.md). Every skill folder is self-contained and follows the open Agent Skills format (SKILL.md plus scripts, references, assets and evals).

## Governance

Skills analyze and draft. They never execute purchases, payments, awards, bookings, adjustments or customer messages; drafts carry `STATUS: PENDING HUMAN APPROVAL`. See [GOVERNANCE](../docs/GOVERNANCE.md).
