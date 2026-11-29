# SCM Planning (`scm-planning`)

Demand forecasting, forecast value added, inventory policy and S&OP consensus planning.

## Skills

| Skill | What it does | Script | Connector tool |
|---|---|---|---|
| [`demand-forecasting`](skills/demand-forecasting/SKILL.md) | Measure and improve demand forecast quality: WAPE, MAPE, bias, tracking signal and forecast value added (FVA) versus a naive baseline, per SKU and portfolio, plus a statistical baseline | forecast_metrics.py | forecast_accuracy |
| [`inventory-optimization`](skills/inventory-optimization/SKILL.md) | Set and review inventory policy per SKU: ABC/XYZ segmentation, EOQ, safety stock for a target cycle service level with demand and lead-time variability, reorder points and holding cost, with sensitivity tests | inventory_policy.py | inventory_policy |
| [`sop-consensus-planning`](skills/sop-consensus-planning/SKILL.md) | Run the consensus demand planning step of S&OP: reconcile statistical, sales and marketing inputs, enforce documented overrides, check demand against capacity, measure the value added by consensus, and prepare the demand review pack | consensus_gap.py | sop_consensus_check |

## Commands (workflows)

| Command | Workflow | Purpose |
|---|---|---|
| [`/forecast-review`](commands/forecast-review.md) | gap fill | Review forecast accuracy, bias and value added, and draft fixes for the demand review |
| [`/inventory-policy`](commands/inventory-policy.md) | gap fill | Recompute inventory policy (ABC/XYZ, EOQ, safety stock, reorder points) and draft parameter changes |
| [`/sop-cycle`](commands/sop-cycle.md) | WF-0033 | Run the monthly consensus demand planning cycle (WF-0033) up to the demand review |

## Agents

- [`demand-planner`](agents/demand-planner.md): Specialist for demand forecasting, S&OP consensus and inventory policy. Use for forecast reviews, demand review packs and inventory parameter analysis. Drafts only.

## Install

See the repository [INSTALL guide](../docs/INSTALL.md). Every skill folder is self-contained and follows the open Agent Skills format (SKILL.md plus scripts, references, assets and evals).

## Governance

Skills analyze and draft. They never execute purchases, payments, awards, bookings, adjustments or customer messages; drafts carry `STATUS: PENDING HUMAN APPROVAL`. See [GOVERNANCE](../docs/GOVERNANCE.md).
