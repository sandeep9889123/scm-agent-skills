# SCM AI Ops (`scm-ai-ops`)

AI opportunity scans, KPI reporting, agent and multi-agent design, evaluation and ROI, and the control tower workflow.

## Skills

| Skill | What it does | Script | Connector tool |
|---|---|---|---|
| [`scm-ai-opportunity-scan`](skills/scm-ai-opportunity-scan/SKILL.md) | Map where AI can help a supply chain: break workflows into steps, find bottlenecks, match each to an AI pattern (extraction, retrieval, forecasting, optimization, agentic case work, multi-agent orchestration and more), rate value, readiness and risk, and place use cases on an opportunity matrix with governance gates | opportunity_matrix.py | ai_opportunity_matrix |
| [`scm-kpi-reporting`](skills/scm-kpi-reporting/SKILL.md) | Build a supply chain KPI pack with stated definitions: OTIF, line fill, perfect order, inventory turns, DIO, DSO, DPO and cash-to-cash, with trends, driver trees and data-quality notes | kpi_pack.py | kpi_pack |
| [`scm-agent-design`](skills/scm-agent-design/SKILL.md) | Design an AI agent or multi-agent system for a supply chain workflow: decide whether an agent is needed, choose the architecture (single agent with tools, planner-executor-verifier, supervisor with specialists, event-driven, document pipeline, embedded copilot), define tools with least privilege, approval gates, state, guardrails against prompt injection, evaluation and rollback, and write the agent specification | none | none |
| [`scm-ai-evaluation-roi`](skills/scm-ai-evaluation-roi/SKILL.md) | Evaluate and justify an SCM AI workflow before and after deployment: build golden test sets from real cases, define pass criteria and graders, measure task success, error and cost per successful task, design pilots against a baseline, and model low, base and high ROI with payback and NPV | roi_calc.py | ai_roi |

## Commands (workflows)

| Command | Workflow | Purpose |
|---|---|---|
| [`/scm-ai-scan`](commands/scm-ai-scan.md) | gap fill | Map AI opportunities across SCM workflows and place them on a value-readiness matrix |
| [`/scm-kpi-pack`](commands/scm-kpi-pack.md) | gap fill | Build the monthly supply chain KPI pack with definitions and drivers |
| [`/design-scm-agent`](commands/design-scm-agent.md) | gap fill | Design an AI agent or multi-agent system for an SCM workflow with gates and evaluation |
| [`/scm-ai-roi`](commands/scm-ai-roi.md) | gap fill | Design an AI pilot evaluation and model ROI scenarios |
| [`/scm-control-tower`](commands/scm-control-tower.md) | gap fill | Run a daily cross-functional SCM control tower with specialist agents and an independent verifier |

## Agents

- [`scm-verifier`](agents/scm-verifier.md): Independent checker. Use after any specialist output and before people see it: re-computes numbers from the data, checks claim labels, approval gates and unsupported claims. Does not produce the original analysis.

## Install

See the repository [INSTALL guide](../docs/INSTALL.md). Every skill folder is self-contained and follows the open Agent Skills format (SKILL.md plus scripts, references, assets and evals).

## Governance

Skills analyze and draft. They never execute purchases, payments, awards, bookings, adjustments or customer messages; drafts carry `STATUS: PENDING HUMAN APPROVAL`. See [GOVERNANCE](../docs/GOVERNANCE.md).
