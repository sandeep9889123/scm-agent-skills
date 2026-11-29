# SCM workflow library

Nine curated supply chain workflows with steps, decision points, rules, approvals and AI patterns. Adapted from the author's enterprise workflow taxonomy.

Status for every workflow below: evidence status Inferred, confidence Medium, not yet validated with practitioners. Treat steps as an ASSUMPTION about your process until your process owner confirms them.

| ID | Workflow | Industry | Skill in this repository |
|---|---|---|---|
| WF-0033 | Consensus Demand Planning Cycle | Consumer Packaged Goods | sop-consensus-planning, demand-forecasting |
| WF-0042 | Freight Invoice Audit and Payment | Logistics and Transportation | freight-invoice-audit |
| WF-0043 | Shipment Exception Detection and Resolution | Logistics and Transportation | shipment-exception-management |
| WF-0044 | Dock Appointment, Receiving and Putaway | Warehousing and Distribution | receiving-putaway-control |
| WF-0045 | Cycle Count and Variance Resolution | Warehousing and Distribution | cycle-count-variance |
| WF-0046 | Wave Planning, Picking and Shipping | Warehousing and Distribution | wave-pick-ship-planning |
| WF-0091 | Supplier Invoice Matching and Payment | Cross-Industry | invoice-three-way-match |
| WF-0097 | Sourcing Event and Supplier Selection | Cross-Industry | sourcing-event-evaluation |
| WF-0098 | Supplier Onboarding and Risk Due Diligence | Cross-Industry | supplier-onboarding-due-diligence |

## WF-0033 Consensus Demand Planning Cycle

- Industry and function: Consumer Packaged Goods
- Purpose: Agree one demand plan that supply and finance can execute
- Trigger: Monthly planning cycle starts. Starting condition: Prior-cycle actuals closed
- Inputs: Shipment and consumption history; promotions and launches; customer forecasts; market intelligence
- Primary actor: Demand planner. Owner: VP Supply Chain

Steps:

1. Cleanse history and generate statistical baseline
2. Layer promotions, launches and events
3. Collect sales and marketing input
4. Are overrides justified by evidence (decision)
5. Hold consensus review
6. Publish plan to supply planning and finance
7. Measure accuracy and bias

- Business rules: Overrides recorded with reason; plan at agreed hierarchy level; frozen horizon respected
- Exceptions: New products without history, large customer events
- Escalations: Escalate gaps to executive S&OP
- Approvals: Consensus plan approved in demand review
- Systems: Demand planning system; ERP; trade promotion system; data lake
- Controls: Forecast value-added tracking; assumption log
- KPIs: Forecast accuracy; bias; forecast value added; service level; inventory days

AI redesign: bottleneck today is that planners spend the cycle collecting inputs and reconciling spreadsheets. Redesigned flow: Models produce the baseline and explain drivers, and an assistant gathers inputs and highlights overrides that historically reduced accuracy.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P04 Predictive scoring and forecasting | A0 Insight only | Humans act on scores; thresholds owned by the business. Workflow approvals: Consensus plan approved in demand review |
| P02 Retrieval-grounded knowledge assistant | A1 Draft for human execution | User reviews answers; citations mandatory for decisions. Workflow approvals: Consensus plan approved in demand review |
| P08 Multi-agent orchestration | A2 Acts after per-action human approval | Human checkpoints at hand-offs with business impact. Workflow approvals: Consensus plan approved in demand review |

## WF-0042 Freight Invoice Audit and Payment

- Industry and function: Logistics and Transportation
- Purpose: Pay carriers the contracted amount once and on time
- Trigger: Carrier invoice received. Starting condition: Shipment delivered
- Inputs: Carrier invoice; rate agreements; shipment and proof of delivery data; accessorial rules
- Primary actor: Freight audit analyst. Owner: Director of Transportation

Steps:

1. Capture invoice data
2. Match invoice to shipment and delivery
3. Rate the shipment against contract
4. Is the variance within tolerance (decision)
5. Approve matching invoices
6. Dispute discrepancies with carrier and document
7. Allocate cost to accounts
8. Release payment

- Business rules: Duplicate detection; tolerance thresholds; accessorials need supporting evidence
- Exceptions: Missing proof of delivery, unapproved accessorials, rate not on file
- Escalations: Escalate recurring issues to carrier management
- Approvals: Variances above tolerance approved by transportation manager
- Systems: Transportation management system; freight audit and pay platform; ERP accounts payable; EDI 210/214
- Controls: Segregation between rating and payment; audit trail; accrual reconciliation
- KPIs: First-pass match rate; overcharge recovery; days to pay; cost per invoice

AI redesign: bottleneck today is that invoices in mixed formats are keyed and compared with contracts by hand. Redesigned flow: Extraction reads invoices, a rating engine recalculates charges, and an agent drafts disputes with evidence.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P01 Document intake and extraction | A2 Acts after per-action human approval | Verify low-confidence fields; sample high-confidence output. Workflow approvals: Variances above tolerance approved by transportation manager |
| P03 Rules plus model decision support | A2 Acts after per-action human approval | Human decides adverse or high-impact outcomes; override reasons captured. Workflow approvals: Variances above tolerance approved by transportation manager |
| P07 Agentic case worker | A2 Acts after per-action human approval | Approval for consequential actions; exception queue. Workflow approvals: Variances above tolerance approved by transportation manager |

## WF-0043 Shipment Exception Detection and Resolution

- Industry and function: Logistics and Transportation
- Purpose: Detect delays early and recover service
- Trigger: Tracking event or prediction indicates a shipment at risk. Starting condition: Shipment in transit with visibility feed
- Inputs: Tracking events; estimated arrival; order priority; carrier contacts; weather and congestion data
- Primary actor: Transportation coordinator. Owner: Logistics Control Tower Manager

Steps:

1. Monitor shipments against plan
2. Predict late arrival and impact
3. Does the exception need action (decision)
4. Contact carrier and confirm cause
5. Select recovery option such as reroute, expedite or reschedule
6. Notify customer and update appointment
7. Record cause and claim where due

- Business rules: Customer notification rules; cost approval for expedites
- Exceptions: Carrier unresponsive, customs hold, damage
- Escalations: Escalate to carrier management or claims
- Approvals: Expedite cost above limit approved by manager
- Systems: Visibility platform; transportation management system; telematics; customer portal
- Controls: Root cause coding; carrier scorecards
- KPIs: On-time in full; time to detect; time to resolve; expedite cost

AI redesign: bottleneck today is that coordinators chase carriers by phone and email after delays are visible. Redesigned flow: Predictions flag risk earlier, an agent contacts carriers and proposes recovery options, and coordinators approve costed actions.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P04 Predictive scoring and forecasting | A0 Insight only | Humans act on scores; thresholds owned by the business. Workflow approvals: Expedite cost above limit approved by manager |
| P07 Agentic case worker | A2 Acts after per-action human approval | Approval for consequential actions; exception queue. Workflow approvals: Expedite cost above limit approved by manager |
| P06 Conversational service agent | A3 Acts within guardrails; humans handle exceptions | Seamless handover to people; quality sampling. Workflow approvals: Expedite cost above limit approved by manager |

## WF-0044 Dock Appointment, Receiving and Putaway

- Industry and function: Warehousing and Distribution
- Purpose: Receive goods accurately and make them available to pick quickly
- Trigger: Carrier requests a delivery appointment or arrives. Starting condition: Purchase order or advance ship notice exists
- Inputs: Advance ship notice; purchase order; dock schedule; item master and storage rules
- Primary actor: Receiving clerk. Owner: Warehouse Operations Manager

Steps:

1. Schedule dock appointment
2. Check in trailer and assign door
3. Unload and scan against ASN or PO
4. Are there overages, shortages or damage (decision)
5. Record discrepancies and quality holds
6. Direct putaway by slotting rules
7. Confirm receipt to ERP

- Business rules: Receipt tolerance rules; lot and expiry capture; hazardous storage rules
- Exceptions: No ASN, unreadable labels, temperature breach
- Escalations: Escalate to buyer or supplier
- Approvals: Quality hold release by quality team
- Systems: Warehouse management system; yard and dock scheduling; RF scanning; ERP; EDI 856
- Controls: Blind receiving where required; discrepancy approval; lot traceability
- KPIs: Dock-to-stock time; receiving accuracy; trailer dwell time

AI redesign: bottleneck today is that paper checks and manual door assignment slow receiving. Redesigned flow: Vision counts and identifies pallets, optimization schedules doors and putaway, and extraction reads paperwork without ASN.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P13 Vision inspection | A2 Acts after per-action human approval | Human confirms rejects or critical findings. Workflow approvals: Quality hold release by quality team |
| P05 Constraint optimization | A2 Acts after per-action human approval | Planner approves or overrides plans. Workflow approvals: Quality hold release by quality team |
| P01 Document intake and extraction | A2 Acts after per-action human approval | Verify low-confidence fields; sample high-confidence output. Workflow approvals: Quality hold release by quality team |

## WF-0045 Cycle Count and Variance Resolution

- Industry and function: Warehousing and Distribution
- Purpose: Keep inventory records accurate without full shutdown counts
- Trigger: Count program selects locations or a variance trigger fires. Starting condition: Location activity paused or frozen logically
- Inputs: System quantities; location and item class; movement history
- Primary actor: Inventory control clerk. Owner: Inventory Control Manager

Steps:

1. Generate count tasks by class and risk
2. Perform blind count
3. Is the variance within tolerance (decision)
4. Recount on variance
5. Research transactions for root cause
6. Approve adjustment
7. Record cause and corrective action

- Business rules: Blind counts; tolerance by value class; adjustment authority
- Exceptions: Unlocated stock, unit of measure errors, suspected theft
- Escalations: Escalate to operations and security
- Approvals: Adjustments above threshold approved by inventory manager and finance
- Systems: Warehouse management system; RF or drones for counts; ERP inventory ledger
- Controls: Segregation of counting and adjusting; audit trail
- KPIs: Inventory record accuracy; net and absolute variance; count productivity

AI redesign: bottleneck today is that counting labor is high and root causes are rarely found. Redesigned flow: Drone or camera counts cover more locations, and transaction mining points to the process step that created the variance.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P13 Vision inspection | A2 Acts after per-action human approval | Human confirms rejects or critical findings. Workflow approvals: Adjustments above threshold approved by inventory manager and finance |
| P10 Anomaly detection and monitoring | A0 Insight only | Analysts review ranked alerts. Workflow approvals: Adjustments above threshold approved by inventory manager and finance |
| P11 Process and task mining | A0 Insight only | Process owners interpret findings. Workflow approvals: Adjustments above threshold approved by inventory manager and finance |

## WF-0046 Wave Planning, Picking and Shipping

- Industry and function: Warehousing and Distribution
- Purpose: Ship complete orders on time at lowest labor and freight cost
- Trigger: Orders released to the warehouse. Starting condition: Inventory allocated
- Inputs: Order lines; carrier cut-off times; inventory locations; labor availability
- Primary actor: Wave planner and pickers. Owner: Warehouse Operations Manager

Steps:

1. Group orders into waves or continuous flow by cut-off and zone
2. Allocate inventory and create pick tasks
3. Pick with scan verification
4. Are there shorts (decision)
5. Resolve shorts by alternate location or substitution
6. Pack, label and manifest
7. Load and confirm shipment

- Business rules: Carrier cut-offs; customer labeling and routing guides; FEFO for dated stock
- Exceptions: Inventory short, equipment downtime, carrier no-show
- Escalations: Escalate at-risk orders to customer service
- Approvals: Substitutions approved per customer rules
- Systems: Warehouse management and execution systems; pick technologies; parcel manifesting; transportation management system
- Controls: Scan verification; shipment audit; routing guide compliance
- KPIs: Lines per hour; order cycle time; pick accuracy; on-time shipment

AI redesign: bottleneck today is that static waves cause congestion and missed cut-offs. Redesigned flow: Optimization releases work continuously based on live labor and cut-offs, and robots or assisted picking execute tasks where deployed.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P05 Constraint optimization | A2 Acts after per-action human approval | Planner approves or overrides plans. Workflow approvals: Substitutions approved per customer rules |
| P16 Edge and industrial intelligence | A2 Acts after per-action human approval | Operators keep control authority; safety systems independent. Workflow approvals: Substitutions approved per customer rules |

## WF-0091 Supplier Invoice Matching and Payment

- Industry and function: Cross-Industry / Finance
- Purpose: Pay valid supplier invoices once, on time and with correct coding
- Trigger: Supplier invoice received. Starting condition: Supplier set up in vendor master
- Inputs: Invoice; purchase order; goods receipt; contract; vendor master
- Primary actor: Accounts payable specialist. Owner: Head of Shared Services

Steps:

1. Capture invoice data
2. Validate supplier, tax and duplicate checks
3. Match to purchase order and receipt
4. Does it match within tolerance (decision)
5. Route exceptions to buyer or requester
6. Code non-PO invoices and obtain approval
7. Schedule payment
8. Respond to supplier queries

- Business rules: Three-way match tolerances; delegation of authority; payment terms; e-invoicing mandates where applicable
- Exceptions: Price or quantity mismatch, missing receipt, bank detail change
- Escalations: Escalate suspected fraud to treasury
- Approvals: Non-PO invoices approved per authority matrix
- Systems: ERP accounts payable; invoice capture; supplier portal; e-invoicing networks
- Controls: Segregation of vendor master and payment duties; duplicate controls; bank change verification
- KPIs: Touchless rate; cost per invoice; days payable outstanding; duplicate payments

AI redesign: bottleneck today is that exceptions and supplier queries consume most effort. Redesigned flow: Extraction and matching handle clean invoices, an agent resolves exceptions with buyers and answers supplier queries, and anomaly checks screen for fraud.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P01 Document intake and extraction | A2 Acts after per-action human approval | Verify low-confidence fields; sample high-confidence output. Workflow approvals: Non-PO invoices approved per authority matrix |
| P07 Agentic case worker | A2 Acts after per-action human approval | Approval for consequential actions; exception queue. Workflow approvals: Non-PO invoices approved per authority matrix |
| P10 Anomaly detection and monitoring | A0 Insight only | Analysts review ranked alerts. Workflow approvals: Non-PO invoices approved per authority matrix |

## WF-0097 Sourcing Event and Supplier Selection

- Industry and function: Cross-Industry / Procurement
- Purpose: Select suppliers that give best total value with managed risk
- Trigger: Demand or contract expiry triggers a sourcing project. Starting condition: Category strategy and budget approved
- Inputs: Requirements; spend data; supplier market; evaluation criteria
- Primary actor: Category manager. Owner: Chief Procurement Officer

Steps:

1. Define requirements and evaluation criteria
2. Identify and prequalify suppliers
3. Issue RFx
4. Answer clarifications
5. Evaluate bids commercially and technically
6. Negotiate or run auction (decision)
7. Recommend award
8. Hand over to contracting

- Business rules: Competitive bidding thresholds; conflict of interest rules; evaluation criteria fixed before bids open
- Exceptions: Too few bidders, bids above budget
- Escalations: Escalate to sourcing board
- Approvals: Award approved per authority matrix
- Systems: Source-to-contract suite; supplier database; spend analytics
- Controls: Sealed bid controls; evaluation records
- KPIs: Savings; cycle time; supplier participation

AI redesign: bottleneck today is that bid comparison across non-standard responses is manual. Redesigned flow: Assistant normalizes bids, summarizes differences against criteria and drafts the evaluation for buyer judgment.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P02 Retrieval-grounded knowledge assistant | A1 Draft for human execution | User reviews answers; citations mandatory for decisions. Workflow approvals: Award approved per authority matrix |
| P14 Generative drafting with review | A1 Draft for human execution | Author reviews and owns the output. Workflow approvals: Award approved per authority matrix |
| P04 Predictive scoring and forecasting | A0 Insight only | Humans act on scores; thresholds owned by the business. Workflow approvals: Award approved per authority matrix |

## WF-0098 Supplier Onboarding and Risk Due Diligence

- Industry and function: Cross-Industry / Procurement
- Purpose: Work only with suppliers that meet risk and compliance standards
- Trigger: New supplier requested or periodic review due. Starting condition: Business need approved
- Inputs: Supplier questionnaire; certificates; financials; sanctions and adverse media; security assessments
- Primary actor: Supplier risk analyst. Owner: Head of Third-Party Risk

Steps:

1. Collect supplier data and documents
2. Screen sanctions, ownership and adverse media
3. Assess financial, security, privacy and ESG risk by tier
4. Approve, approve with conditions or reject (decision)
5. Set up vendor master with verified bank details
6. Schedule monitoring and reassessment

- Business rules: Risk tiering; mandatory controls for critical suppliers; bank detail verification
- Exceptions: Incomplete responses, critical findings
- Escalations: Escalate to risk committee
- Approvals: Critical suppliers approved by risk committee
- Systems: Third-party risk platform; ERP vendor master; data providers
- Controls: Segregation of vendor set-up and payment; ongoing monitoring
- KPIs: Onboarding cycle time; overdue assessments; open findings

AI redesign: bottleneck today is that questionnaires and evidence are reviewed manually. Redesigned flow: Extraction reads certificates and reports, an assistant answers assessment questions from evidence with citations, and analysts decide.

| Pattern | Autonomy | Human oversight |
|---|---|---|
| P01 Document intake and extraction | A2 Acts after per-action human approval | Verify low-confidence fields; sample high-confidence output. Workflow approvals: Critical suppliers approved by risk committee |
| P02 Retrieval-grounded knowledge assistant | A1 Draft for human execution | User reviews answers; citations mandatory for decisions. Workflow approvals: Critical suppliers approved by risk committee |
| P09 Computer-use and browser agent | A2 Acts after per-action human approval | Human reviews before submission; session recording. Workflow approvals: Critical suppliers approved by risk committee |
