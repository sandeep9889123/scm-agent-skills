# Agent architectures

Nine architectures for AI agents and AI-in-the-loop systems, with when to use each and the controls each needs. Adapted from the author's AI pattern library.

| Code | Architecture | How it works | When to use | Required controls |
|---|---|---|---|---|
| AP1 | Single agent with tools and approval gates | One agent plans and calls registered tools; consequential actions wait for approval | Contained tasks in one domain | Tool allow-list; approval gates; full trace |
| AP2 | Retrieval-grounded assistant | Retrieval over governed content, optionally a knowledge graph, with cited answers | Knowledge-heavy questions and summaries | Access control at retrieval; citation checks |
| AP3 | Planner, executor and verifier | Separate planning, execution and independent verification steps | Long tasks where errors compound | Verifier independence; step budgets |
| AP4 | Supervisor with specialist agents | A supervisor routes work to specialist agents sharing state | Cross-functional processes | Per-agent permissions; human checkpoints at hand-offs |
| AP5 | Event-driven agent | Agents triggered by business events from queues or streams | High-volume operational flows | Idempotent actions; dead-letter queues; rate limits |
| AP6 | Document pipeline with rules and model adjudication | Extraction, validation rules, model reading of evidence, human queue | Document-centric decisions | Confidence thresholds; decision log |
| AP7 | Sandboxed computer-use agent | Agent operates user interfaces inside a sandbox with step verification | Systems without APIs | Credential vault; recording; review before submit |
| AP8 | Embedded copilot | Assistant inside the system of record that drafts and suggests | Expert-led work | User remains author; logging |
| AP9 | Model plus action loop | Predictive, optimization or vision model feeds a decision or work-order loop | Monitoring, planning and inspection | Model monitoring; override capture |

## Choosing

 - Contained task in one domain, few tools: AP1.
 - Long task where errors compound: AP3, with an independent verifier.
 - Cross-functional process (planning, procurement, logistics, warehouse): AP4, each specialist with its own permissions and a human checkpoint at every hand-off with business impact.
 - High-volume operational events: AP5, with idempotent actions and dead-letter queues.
 - Document-centric decisions (invoices, certificates, customs papers): AP6.
 - No API available: AP7, sandboxed, with review before submit.
 - Expert-led work inside a system of record: AP8.
 - Forecasting, optimization or vision feeding a work queue: AP9.

## Autonomy levels

| Level | Meaning | Allowed in this repository |
|---|---|---|
| A0 | Insight only | Yes |
| A1 | Draft for human execution | Yes (default) |
| A2 | Acts after per-action human approval | Design only; needs governance board approval to build |
| A3 | Acts within guardrails; humans handle exceptions | Not used |
