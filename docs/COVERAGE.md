# Coverage map

How the repository covers twelve common areas of AI in supply chain management, the enterprise taxonomy nodes behind each skill, and the curated workflows it implements.

## By area

| Area | Skills | Commands |
|---|---|---|
| 1. Supply chain strategy and planning | `sop-consensus-planning`, `scm-ai-opportunity-scan` | `/scm-ai-scan`, `/scm-control-tower`, `/sop-cycle` |
| 2. Demand forecasting and inventory optimization | `demand-forecasting`, `inventory-optimization`, `sop-consensus-planning`, `cycle-count-variance` | `/cycle-count`, `/forecast-review`, `/inventory-policy`, `/scm-control-tower`, `/sop-cycle` |
| 3. Procurement and supplier intelligence | `sourcing-event-evaluation`, `supplier-onboarding-due-diligence`, `supplier-performance-scorecard`, `requisition-to-po-compliance` | `/onboard-supplier`, `/p2p-compliance`, `/sourcing-event`, `/supplier-qbr` |
| 4. Spend analysis and cost reduction | `spend-analysis`, `should-cost-tco`, `requisition-to-po-compliance`, `freight-invoice-audit` | `/freight-audit`, `/p2p-compliance`, `/should-cost`, `/sourcing-event`, `/spend-analysis` |
| 5. Supply chain research and market intelligence | `supplier-risk-monitoring`, `market-intelligence-brief` | `/market-brief`, `/onboard-supplier`, `/scm-control-tower`, `/should-cost`, `/sourcing-event`, `/spend-analysis`, `/supplier-qbr`, `/supplier-risk-review` |
| 6. Logistics, transportation and operations | `carrier-selection-planning`, `freight-invoice-audit`, `shipment-exception-management`, `customs-trade-compliance`, `receiving-putaway-control`, `wave-pick-ship-planning`, `returns-disposition` | `/carrier-plan`, `/freight-audit`, `/order-exceptions`, `/receive-putaway`, `/returns-triage`, `/scm-control-tower`, `/shipment-exceptions`, `/trade-precheck`, `/wave-plan` |
| 7. Sourcing and supplier risk management | `should-cost-tco`, `sourcing-event-evaluation`, `supplier-onboarding-due-diligence`, `customs-trade-compliance`, `supplier-risk-monitoring` | `/onboard-supplier`, `/scm-control-tower`, `/should-cost`, `/sourcing-event`, `/spend-analysis`, `/supplier-qbr`, `/supplier-risk-review`, `/trade-precheck` |
| 8. Order management and exception handling | `invoice-three-way-match`, `shipment-exception-management`, `order-exception-management`, `returns-disposition` | `/invoice-match`, `/order-exceptions`, `/returns-triage`, `/scm-control-tower`, `/shipment-exceptions`, `/wave-plan` |
| 9. Supply chain analytics and reporting | `supplier-performance-scorecard`, `cycle-count-variance`, `scm-kpi-reporting` | `/cycle-count`, `/scm-control-tower`, `/scm-kpi-pack`, `/supplier-qbr` |
| 10. Building agents and multi-agent systems | `scm-ai-opportunity-scan`, `scm-agent-design` | `/design-scm-agent`, `/scm-ai-scan` |
| 11. AI integrations, tools and automation | `scm-agent-design`, `scm-connector-setup` | `/connect-scm-data`, `/design-scm-agent` |
| 12. Deployment, evaluation and ROI | `scm-ai-evaluation-roi` | `/design-scm-agent`, `/scm-ai-roi`, `/scm-ai-scan`, `/scm-control-tower`, `/sop-cycle` |

## By skill

| Skill | Plugin | Taxonomy | Workflow | AI patterns | Autonomy |
|---|---|---|---|---|---|
| `demand-forecasting` | scm-planning | F09-01 Demand and Supply Planning; I12-01 Demand Planning and S&OP | WF-0033 Consensus Demand Planning Cycle (steps 1 and 7) | P04 Predictive scoring and forecasting | A0 |
| `inventory-optimization` | scm-planning | F09-01 Demand and Supply Planning; I10-04 Inventory and Replenishment; I13-06 Supply and Materials Management | Gap fill: no curated workflow yet | P04 Predictive scoring and forecasting; P05 Constraint optimization | A1 |
| `sop-consensus-planning` | scm-planning | I12-01 Demand Planning and S&OP; F09-01 Demand and Supply Planning | WF-0033 Consensus Demand Planning Cycle | P04 Predictive scoring; P02 Retrieval-grounded assistant; P08 Multi-agent orchestration | A1 |
| `spend-analysis` | scm-procurement | F08-01 Sourcing and Category Management; F01-03 Procure to Pay | Gap fill: feeds WF-0097 sourcing events | P15 Entity resolution and knowledge graph; P04 Predictive scoring | A0 |
| `should-cost-tco` | scm-procurement | F08-01 Sourcing and Category Management | Gap fill: supports WF-0097 evaluation and negotiation | P05 Constraint optimization; P14 Generative drafting with review | A1 |
| `sourcing-event-evaluation` | scm-procurement | F08-01 Sourcing and Category Management | WF-0097 Sourcing Event and Supplier Selection | P02 Retrieval-grounded assistant; P14 Generative drafting with review; P04 Predictive scoring | A1 |
| `supplier-onboarding-due-diligence` | scm-procurement | F08-02 Contracting and Supplier Management | WF-0098 Supplier Onboarding and Risk Due Diligence | P01 Document intake and extraction; P02 Retrieval-grounded assistant; P09 Computer-use agent | A1 |
| `supplier-performance-scorecard` | scm-procurement | F08-02 Contracting and Supplier Management | Gap fill: supplier management | P04 Predictive scoring; P10 Anomaly detection | A0 |
| `requisition-to-po-compliance` | scm-procurement | F08-03 Requisition to Order; F01-03 Procure to Pay | Gap fill: requisition to order | P03 Rules plus model decision support; P10 Anomaly detection | A1 |
| `invoice-three-way-match` | scm-procurement | F01-03 Procure to Pay | WF-0091 Supplier Invoice Matching and Payment | P01 Document intake and extraction; P07 Agentic case worker; P10 Anomaly detection | A1 |
| `carrier-selection-planning` | scm-logistics | I16-01 Transportation Planning and Routing; I16-02 Freight Booking and Carrier Management; F09-02 Logistics and Fulfillment | Gap fill: transportation planning | P05 Constraint optimization | A1 |
| `freight-invoice-audit` | scm-logistics | I16-05 Freight Audit and Settlement | WF-0042 Freight Invoice Audit and Payment | P01 Document intake and extraction; P03 Rules plus model decision support; P07 Agentic case worker | A1 |
| `shipment-exception-management` | scm-logistics | I16-03 Shipment Execution and Visibility; F09-03 Supply Chain Risk and Visibility | WF-0043 Shipment Exception Detection and Resolution | P04 Predictive scoring; P07 Agentic case worker; P06 Conversational service agent | A1 |
| `customs-trade-compliance` | scm-logistics | I16-04 Customs and Trade Compliance | Gap fill: customs and trade compliance | P01 Document intake and extraction; P02 Retrieval-grounded assistant | A1 |
| `order-exception-management` | scm-logistics | I11-04 Order Management and Fulfillment; F09-02 Logistics and Fulfillment | Gap fill: order management and exception handling | P05 Constraint optimization; P07 Agentic case worker; P06 Conversational service agent | A1 |
| `receiving-putaway-control` | scm-warehousing | I17-01 Inbound Receiving and Putaway | WF-0044 Dock Appointment, Receiving and Putaway | P13 Vision inspection; P05 Constraint optimization; P01 Document intake | A1 |
| `cycle-count-variance` | scm-warehousing | I17-02 Inventory Control and Cycle Counting | WF-0045 Cycle Count and Variance Resolution | P13 Vision inspection; P10 Anomaly detection; P11 Process and task mining | A1 |
| `wave-pick-ship-planning` | scm-warehousing | I17-03 Order Picking, Packing and Shipping | WF-0046 Wave Planning, Picking and Shipping | P05 Constraint optimization; P16 Edge and industrial intelligence | A1 |
| `returns-disposition` | scm-warehousing | I17-05 Returns Processing; I11-06 Returns and Reverse Logistics | Gap fill: returns and reverse logistics | P13 Vision inspection; P03 Rules plus model decision support | A1 |
| `supplier-risk-monitoring` | scm-risk-intelligence | F09-03 Supply Chain Risk and Visibility; F08-02 Contracting and Supplier Management | Gap fill: extends WF-0098 into continuous monitoring | P10 Anomaly detection; P02 Retrieval-grounded assistant; P15 Entity resolution | A0 |
| `market-intelligence-brief` | scm-risk-intelligence | F08-01 Sourcing and Category Management; F09-03 Supply Chain Risk and Visibility | Gap fill: supply chain research and market intelligence | P02 Retrieval-grounded assistant; P14 Generative drafting with review | A1 |
| `scm-ai-opportunity-scan` | scm-ai-ops | Cross-functional: F08 Procurement, F09 Supply Chain, I16 Logistics, I17 Warehousing | Uses the workflow library in references/workflow-library.md | P01 to P18 (references/ai-patterns.md) | A0 |
| `scm-kpi-reporting` | scm-ai-ops | F09-03 Supply Chain Risk and Visibility; F09-02 Logistics and Fulfillment | Gap fill: supply chain analytics and reporting | P02 Retrieval-grounded assistant; P14 Generative drafting with review | A1 |
| `scm-agent-design` | scm-ai-ops | Cross-functional | Any workflow in references/workflow-library.md | AP1 to AP9 agent architectures (references/architectures.md) | Design only |
| `scm-ai-evaluation-roi` | scm-ai-ops | Cross-functional | Applies to any AI workflow in this repository | P18 Evaluation and governance harness | A0 |
| `scm-connector-setup` | scm-connectors | Cross-functional | Integration for every skill | Model Context Protocol (MCP) connector, read-only | A0 |

## Curated workflows

| Workflow | Skill | Command |
|---|---|---|
| WF-0033 | demand-forecasting, inventory-optimization, scm-ai-evaluation-roi, sop-consensus-planning | `/sop-cycle` |
| WF-0097 | should-cost-tco, sourcing-event-evaluation, spend-analysis, supplier-onboarding-due-diligence, supplier-risk-monitoring | `/sourcing-event` |
| WF-0098 | supplier-onboarding-due-diligence, supplier-risk-monitoring | `/onboard-supplier` |
| WF-0091 | invoice-three-way-match | `/invoice-match` |
| WF-0042 | freight-invoice-audit | `/freight-audit` |
| WF-0043 | order-exception-management, shipment-exception-management | `/shipment-exceptions` |
| WF-0044 | receiving-putaway-control | `/receive-putaway` |
| WF-0045 | cycle-count-variance | `/cycle-count` |
| WF-0046 | order-exception-management, wave-pick-ship-planning | `/wave-plan` |

Details of each workflow (steps, decisions, rules, approvals, AI redesign) are in [WORKFLOW_LIBRARY.md](WORKFLOW_LIBRARY.md). Status: inferred from practice sources, not yet validated with practitioners.

## Gap-fill skills

Areas the curated workflow set did not cover yet, built from standard practice: inventory policy, spend analysis, should-cost and TCO, supplier scorecards, requisition-to-PO compliance, carrier selection, customs pre-checks, order exceptions, returns, supplier risk monitoring, market intelligence, KPI reporting, AI opportunity scans, agent design, evaluation and ROI, and connector set-up.

## Counts

| Asset | Count |
|---|---|
| plugins | 7 |
| skills | 26 |
| commands (workflows) | 27 |
| agents | 6 |
| templates | 26 |
| checklists | 26 |
| scripts | 25 |
| eval cases | 78 |
| prompts | 78 |
