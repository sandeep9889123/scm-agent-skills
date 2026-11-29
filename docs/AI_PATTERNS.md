# AI pattern library for supply chain work

Eighteen reusable AI patterns. Each lists what it does, how it is usually built, the data it needs, the autonomy level it typically runs at, the oversight it needs, its main risks and how to evaluate it. Adapted from the author's AI pattern library.

Autonomy levels: A0 insight only; A1 draft for human execution; A2 acts after per-action human approval; A3 acts within guardrails while people handle exceptions. Skills in this repository run at A0 or A1.

## P01 Document intake and extraction

- Class: Multimodal AI
- Capability: Read forms, scans, emails and images into structured, validated fields
- Architecture: Layout-aware extraction model or multimodal LLM, schema validation, confidence thresholds, human verification queue
- Data needed: Representative labeled documents per type; field definitions; reference data for validation
- Integrations: Email, scanners, document stores, system of record APIs
- Typical autonomy: A2
- Human oversight: Verify low-confidence fields; sample high-confidence output
- Security: Sensitive data handling, redaction, retention limits
- Risks: Silent extraction errors; drift when layouts change
- Evaluate with: Field-level precision and recall per document type; drift monitoring; verification sampling
- Complexity: Medium. Maturity: Established in production use
- Agent architectures: AP6

## P02 Retrieval-grounded knowledge assistant

- Class: Generative AI
- Capability: Answer and summarize from enterprise content with citations
- Architecture: Hybrid retrieval (keyword plus vector, optionally knowledge graph), grounded generation, citation check
- Data needed: Curated, access-controlled content with metadata and freshness signals
- Integrations: Document management, wikis, policy stores, ticket history
- Typical autonomy: A1
- Human oversight: User reviews answers; citations mandatory for decisions
- Security: Row-level access control enforced at retrieval
- Risks: Hallucinated or outdated answers; retrieval misses
- Evaluate with: Groundedness, citation accuracy and retrieval recall on a curated question set
- Complexity: Medium. Maturity: Established in production use; GraphRAG variants emerging
- Agent architectures: AP2

## P03 Rules plus model decision support

- Class: Decision intelligence
- Capability: Recommend a decision by combining explicit policy rules with model-read evidence
- Architecture: Rules engine for hard constraints, model for evidence reading, decision log with rationale, mandatory human sign-off for adverse outcomes
- Data needed: Machine-readable policies; historical decisions with outcomes
- Integrations: Policy stores, case management, system of record
- Typical autonomy: A2
- Human oversight: Human decides adverse or high-impact outcomes; override reasons captured
- Security: Decision data lineage; segregation of duties
- Risks: Automation bias; unfair outcomes; policy drift
- Evaluate with: Agreement with expert decisions; adverse-impact testing; override analysis
- Complexity: High. Maturity: Established for rules; model-assisted variants emerging and require governance
- Agent architectures: AP6;AP8

## P04 Predictive scoring and forecasting

- Class: Predictive AI
- Capability: Estimate a probability, quantity or time to event
- Architecture: Gradient boosting, time-series or deep models with feature store, monitoring and retraining
- Data needed: Sufficient labeled history; stable definitions of outcome
- Integrations: Data warehouse or lake, operational systems for scoring
- Typical autonomy: A0
- Human oversight: Humans act on scores; thresholds owned by the business
- Security: Model access control; privacy of training data
- Risks: Drift; feedback loops; bias
- Evaluate with: Backtesting; calibration; stability and fairness monitoring
- Complexity: Medium. Maturity: Established in production use
- Agent architectures: AP9

## P05 Constraint optimization

- Class: Optimization
- Capability: Choose schedules, routes, allocations or prices under constraints
- Architecture: Mathematical programming or heuristics fed by forecasts, with scenario comparison and user overrides
- Data needed: Accurate constraints, costs and master data
- Integrations: Planning, scheduling and execution systems
- Typical autonomy: A2
- Human oversight: Planner approves or overrides plans
- Security: Protection of commercially sensitive parameters
- Risks: Infeasible plans from bad data; override fatigue
- Evaluate with: Plan quality against baseline in simulation; adoption and override rate
- Complexity: High. Maturity: Established in production use
- Agent architectures: AP9

## P06 Conversational service agent

- Class: Agentic AI
- Capability: Handle requests in natural language over chat, messaging or voice and complete routine transactions
- Architecture: Speech and language models, intent and policy layer, tool calls to systems, escalation with context
- Data needed: Knowledge base; intent taxonomy; transaction APIs
- Integrations: Contact center, CRM, order and billing systems
- Typical autonomy: A3
- Human oversight: Seamless handover to people; quality sampling
- Security: Authentication before account actions; disclosure that the user is talking to AI
- Risks: Wrong answers; customer frustration; prompt injection
- Evaluate with: Resolution rate, containment quality, safety testing, customer satisfaction
- Complexity: Medium. Maturity: Established for routine intents; voice agents for complex cases emerging
- Agent architectures: AP1;AP5

## P07 Agentic case worker

- Class: Agentic AI
- Capability: Work a case end to end: gather evidence, take system actions within limits and prepare decisions
- Architecture: Tool-using agent with planning, tool registry, approval gates, state store and full trace
- Data needed: Process definitions; API access to systems; historical cases
- Integrations: System of record APIs, email, messaging, ticketing
- Typical autonomy: A2
- Human oversight: Approval for consequential actions; exception queue
- Security: Least-privilege tool scopes; audit of every action
- Risks: Compounding errors over long tasks; unsafe actions
- Evaluate with: Task success on replayed cases; action safety tests; cost and latency per case
- Complexity: High. Maturity: Emerging; production deployments are bounded and supervised
- Agent architectures: AP1;AP3;AP5

## P08 Multi-agent orchestration

- Class: Multi-agent orchestration
- Capability: Coordinate specialist agents across functions or systems for a multi-step outcome
- Architecture: Supervisor or planner with specialist workers, shared state, verifier agent and human checkpoints
- Data needed: Clear task decomposition; shared process state
- Integrations: Several systems of record and collaboration tools
- Typical autonomy: A2
- Human oversight: Human checkpoints at hand-offs with business impact
- Security: Per-agent permissions; isolation between tenants
- Risks: Coordination failures; cost growth; hard-to-debug behavior
- Evaluate with: End-to-end scenario tests; trace-based evaluation; cost budgets
- Complexity: High. Maturity: Emerging; limited evidence at enterprise scale
- Agent architectures: AP4;AP3

## P09 Computer-use and browser agent

- Class: Computer-use agents
- Capability: Operate applications through their user interface where no API exists
- Architecture: Vision-language model driving a sandboxed browser or desktop, step verification and human review of submissions
- Data needed: Stable target applications; documented procedures
- Integrations: Portals, legacy desktop and web applications
- Typical autonomy: A2
- Human oversight: Human reviews before submission; session recording
- Security: Credential vaulting; sandboxing; site terms of use
- Risks: Brittle to interface change; slow; mis-clicks
- Evaluate with: Step success rate on recorded tasks; regression on interface changes
- Complexity: High. Maturity: Emerging; reliability unproven at scale
- Agent architectures: AP7

## P10 Anomaly detection and monitoring

- Class: Predictive AI
- Capability: Detect unusual events in transactions, signals or records
- Architecture: Statistical and machine-learned detectors with alert ranking, explanation and feedback
- Data needed: Clean event history; labeled incidents where available
- Integrations: Event streams, data platforms, case management
- Typical autonomy: A0
- Human oversight: Analysts review ranked alerts
- Security: Access to sensitive transaction data controlled
- Risks: Alert fatigue; missed novel patterns
- Evaluate with: Precision at top-k; detection lead time; false positive rate
- Complexity: Medium. Maturity: Established in production use
- Agent architectures: AP9;AP5

## P11 Process and task mining

- Class: Process mining
- Capability: Discover how work really flows and where it stalls
- Architecture: Event-log extraction, process discovery, conformance checking, task capture
- Data needed: Event logs with case identifiers and timestamps
- Integrations: ERP, CRM, ITSM, workflow tools
- Typical autonomy: A0
- Human oversight: Process owners interpret findings
- Security: Employee monitoring law and works council agreements
- Risks: Incomplete logs; misread variants
- Evaluate with: Log coverage; validation of findings with process owners
- Complexity: Medium. Maturity: Established in production use
- Agent architectures: AP9

## P12 Digital twin and simulation

- Class: Digital twins
- Capability: Test decisions on a model of a plant, network or process before acting
- Architecture: Physics or discrete-event model calibrated with operational data, scenario engine
- Data needed: Engineering models; calibrated operating data
- Integrations: Historians, planning systems, engineering tools
- Typical autonomy: A0
- Human oversight: Engineers validate scenarios
- Security: Protection of engineering IP
- Risks: Model not representative; high upkeep
- Evaluate with: Calibration error against history; scenario back-testing
- Complexity: High. Maturity: Established in asset-heavy industries; process twins emerging
- Agent architectures: AP9

## P13 Vision inspection

- Class: Multimodal AI
- Capability: Detect, count, grade or measure from images and video
- Architecture: Computer vision models at edge or cloud with review workflow
- Data needed: Labeled images across conditions; defect taxonomy
- Integrations: Cameras, drones, inspection apps, quality systems
- Typical autonomy: A2
- Human oversight: Human confirms rejects or critical findings
- Security: Privacy when people are in view
- Risks: Lighting and condition shift; rare defects missed
- Evaluate with: Per-class recall on held-out conditions; false reject rate
- Complexity: Medium. Maturity: Established in production use
- Agent architectures: AP6;AP9

## P14 Generative drafting with review

- Class: Generative AI
- Capability: Draft documents, messages, narratives or code for expert review
- Architecture: LLM with templates, retrieval of facts, style and policy checks
- Data needed: Approved templates and source facts
- Integrations: Document tools, email, case systems
- Typical autonomy: A1
- Human oversight: Author reviews and owns the output
- Security: No confidential data to unapproved models
- Risks: Plausible but wrong content; tone or policy breaches
- Evaluate with: Factual accuracy against sources; edit distance; reviewer acceptance
- Complexity: Low. Maturity: Established in production use
- Agent architectures: AP8;AP2

## P15 Entity resolution and knowledge graph

- Class: Decision intelligence
- Capability: Link records about the same party, product or asset and expose relationships
- Architecture: Matching models, graph store, lineage and stewardship workflow
- Data needed: Reference data; match keys; steward capacity
- Integrations: Master data, registries, CRM, ERP
- Typical autonomy: A2
- Human oversight: Stewards confirm uncertain matches
- Security: Privacy rules for linking personal data
- Risks: False merges; stale links
- Evaluate with: Match precision and recall on labeled pairs
- Complexity: High. Maturity: Established in production use
- Agent architectures: AP2

## P16 Edge and industrial intelligence

- Class: Robotics or physical AI
- Capability: Run models near equipment for low-latency sensing and control support
- Architecture: Edge inference, OT integration, fleet model management
- Data needed: Sensor data; safe operating envelopes
- Integrations: PLCs, SCADA, historians, robots and vehicles
- Typical autonomy: A2
- Human oversight: Operators keep control authority; safety systems independent
- Security: OT network segmentation
- Risks: Safety impact; connectivity loss
- Evaluate with: Shadow-mode trials; safety case; latency and availability
- Complexity: High. Maturity: Established for monitoring; autonomy in open environments is research-stage
- Agent architectures: AP9

## P17 Privacy-preserving analytics

- Class: Predictive AI
- Capability: Learn from sensitive data without centralizing or exposing it
- Architecture: Federated learning, synthetic data or confidential computing
- Data needed: Partner data agreements; privacy budget
- Integrations: Partner data platforms
- Typical autonomy: A0
- Human oversight: Privacy officer approves design
- Security: Formal privacy guarantees documented
- Risks: Utility loss; governance complexity
- Evaluate with: Privacy risk assessment; utility versus baseline
- Complexity: High. Maturity: Research-stage to early adoption for most enterprise uses
- Agent architectures: AP9

## P18 Evaluation and governance harness

- Class: Human-AI collaboration
- Capability: Test, monitor and control AI systems across their life cycle
- Architecture: Evaluation suites, guardrails, tracing, cost and quality dashboards, approval records
- Data needed: Golden datasets; policy definitions; production traces
- Integrations: Model gateways, CI/CD, GRC tools
- Typical autonomy: A0
- Human oversight: Governance committee owns thresholds
- Security: Protect evaluation data and traces
- Risks: False assurance from weak tests
- Evaluate with: Coverage of test suites; incident correlation
- Complexity: Medium. Maturity: Established practice; tooling maturing
- Agent architectures: AP1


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
