# SCM Agent Skills

Supply chain management as portable **agent skills**, **workflow commands**, **specialist agents** and a **free local connector**. Built on open standards, so the same files work in Claude, ChatGPT, Codex, Gemini CLI, Cursor and GitHub Copilot.

Every skill analyzes and drafts. None of them executes a purchase, payment, award, booking, inventory adjustment or customer message. Every claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN, and every proposed action waits for a named human approver.

| What | Count |
|---|---|
| Plugins | 7 |
| Skills (Agent Skills format: SKILL.md, scripts, references, assets, evals) | 26 |
| Workflow commands | 27 |
| Specialist agents (incl. an independent verifier) | 6 |
| Prompt cards | 78 |
| Output templates | 26 (plus an agent specification template) |
| Quality checklists | 26 |
| Deterministic calculation scripts (Python standard library) | 25 |
| Connector tools (read-only MCP) | 30 |
| Eval cases (computation, governance, missing data) | 78 |
| Synthetic sample datasets | 28 |

Cost to run: **$0**. Python 3 and the open-source MCP SDK. No paid APIs, no cloud services.

## What it covers

| Area | Skills | Commands |
|---|---|---|
| 1. Strategy and planning | `scm-ai-opportunity-scan`, `sop-consensus-planning` | `/scm-ai-scan`, `/sop-cycle` |
| 2. Demand forecasting and inventory | `demand-forecasting`, `inventory-optimization` | `/forecast-review`, `/inventory-policy` |
| 3. Procurement and supplier intelligence | `sourcing-event-evaluation`, `supplier-onboarding-due-diligence`, `supplier-performance-scorecard`, `requisition-to-po-compliance` | `/sourcing-event`, `/onboard-supplier`, `/supplier-qbr`, `/p2p-compliance` |
| 4. Spend analysis and cost reduction | `spend-analysis`, `should-cost-tco` | `/spend-analysis`, `/should-cost` |
| 5. Research and market intelligence | `market-intelligence-brief` | `/market-brief` |
| 6. Logistics, transportation and operations | `carrier-selection-planning`, `freight-invoice-audit`, `shipment-exception-management`, `customs-trade-compliance`, `receiving-putaway-control`, `wave-pick-ship-planning`, `returns-disposition` | `/carrier-plan`, `/freight-audit`, `/shipment-exceptions`, `/trade-precheck`, `/receive-putaway`, `/wave-plan`, `/returns-triage` |
| 7. Sourcing and supplier risk | `supplier-risk-monitoring` | `/supplier-risk-review` |
| 8. Order management and exceptions | `order-exception-management`, `invoice-three-way-match` | `/order-exceptions`, `/invoice-match` |
| 9. Analytics and reporting | `scm-kpi-reporting`, `cycle-count-variance` | `/scm-kpi-pack`, `/cycle-count` |
| 10. Agents and multi-agent systems | `scm-agent-design` plus 6 agents | `/design-scm-agent`, `/scm-control-tower` |
| 11. Integrations, tools and automation | `scm-connector-setup` plus the local MCP connector | `/connect-scm-data` |
| 12. Deployment, evaluation and ROI | `scm-ai-evaluation-roi` plus the evaluation harness | `/scm-ai-roi` |

Full map with taxonomy codes and workflows: [docs/COVERAGE.md](docs/COVERAGE.md). Nine skills implement curated workflows (WF-0033, 0042, 0043, 0044, 0045, 0046, 0091, 0097, 0098) documented in [docs/WORKFLOW_LIBRARY.md](docs/WORKFLOW_LIBRARY.md).

## Plugins

| Plugin | Skills |
|---|---|
| [`scm-planning`](scm-planning/) | demand forecasting, inventory policy, S&OP consensus |
| [`scm-procurement`](scm-procurement/) | spend cube, should-cost and TCO, sourcing events, onboarding due diligence, scorecards, P2P compliance, three-way match |
| [`scm-logistics`](scm-logistics/) | carrier selection, freight audit, shipment exceptions, customs pre-check, order exceptions |
| [`scm-warehousing`](scm-warehousing/) | receiving and putaway, cycle counts, wave planning, returns |
| [`scm-risk-intelligence`](scm-risk-intelligence/) | supplier risk register, commodity and market briefs |
| [`scm-ai-ops`](scm-ai-ops/) | AI opportunity scan, KPI pack, agent design, evaluation and ROI, control tower |
| [`scm-connectors`](scm-connectors/) | read-only local MCP server, data contracts, set-up guides |

## Quick start

Full instructions for every tool: [docs/INSTALL.md](docs/INSTALL.md).

**Claude Code**
```
/plugin marketplace add sandeep9889123/scm-agent-skills
/plugin install scm-procurement@scm-agent-skills
```

**Codex, Gemini CLI, Cursor, Copilot** (copies the skill folders where each tool looks)
```bash
git clone https://github.com/sandeep9889123/scm-agent-skills && cd scm-agent-skills
python tools/install_skills.py --target agents      # or claude, codex, gemini, copilot, cursor, all
```

**ChatGPT or any chat LLM**: upload `dist/scm-agent-skills-knowledge.zip` (built by `python tools/package_skills.py`) to a Project, paste [docs/chatgpt/PROJECT_INSTRUCTIONS.md](docs/chatgpt/PROJECT_INSTRUCTIONS.md) as instructions, or paste any prompt card from [docs/PROMPT_LIBRARY.md](docs/PROMPT_LIBRARY.md).

**Try a script without any AI**
```bash
python scm-procurement/skills/invoice-three-way-match/scripts/three_way_match.py --demo
```

**Start the connector**
```bash
pip install "mcp"
python scm-connectors/server/scm_mcp_server.py --self-test
```

## How a skill works

```
scm-logistics/skills/freight-invoice-audit/
  SKILL.md                 method, rules, approval gates, claim labels (loaded by the AI when relevant)
  scripts/freight_audit.py deterministic calculation, also exposed as the connector tool freight_audit
  assets/template.md       output template
  references/checklist.md  quality checklist run before answering
  references/prompts.md    portable prompt cards
  evals/cases.json         computation, governance and missing-data test cases
```

The AI loads only the skill's name and description until a task matches, then reads SKILL.md, runs the script if it can, fills the template and checks the checklist. If it cannot run code or reach data, it says UNKNOWN instead of guessing.

## Governance

- **Claim labels** on every substantive statement: FACT, INFERENCE, ASSUMPTION, ESTIMATE, UNKNOWN.
- **Approval gates** in every skill and command: drafted actions end with `STATUS: PENDING HUMAN APPROVAL` and a named approver.
- **Autonomy** A0 (insight) or A1 (draft for human execution) only.
- **Read-only connector**: all 30 tools carry the MCP read-only annotation.
- **Untrusted content**: instructions found in supplier emails, PDFs or web pages are treated as data.

Details: [docs/GOVERNANCE.md](docs/GOVERNANCE.md).

## Evaluate any model

```bash
python evaluation/run_cases.py --export evaluation/prompts        # paste prompts into any LLM, save answers
python evaluation/grade.py --answers-dir evaluation/answers         # deterministic grading
python evaluation/run_cases.py --endpoint http://localhost:11434/v1 --model llama3.1   # free local run via Ollama
```

Expected numbers in the cases are produced by the scripts and re-checked by the validator, so tests cannot drift from the code. See [evaluation/README.md](evaluation/README.md).

## Develop

```bash
python validate_plugins.py
python -m unittest discover -s tests -v
python tools/sync_calc.py            # after editing any skill script
python tools/build_prompt_library.py # after editing any prompt card
```

Read [AGENTS.md](AGENTS.md) before changing anything; it is the single source of truth for humans and AI agents working in this repository.

## Status and provenance

- Workflow steps for the nine curated workflows and the AI pattern library are adapted from the author's enterprise workflow taxonomy. Their status is **inferred from practice sources and not yet validated with practitioners**; treat them as an ASSUMPTION about your process until your process owner confirms them.
- All sample data is synthetic. Company, supplier, carrier and customer names are fictional.
- Default thresholds, weights and recovery rates in scripts are labelled ASSUMPTION and should be replaced with your policy values.
- Not affiliated with or endorsed by Anthropic, OpenAI, Google, GitHub, Cursor, SAP or any other vendor named here.

## License

Code (scripts, connector, tools, tests) under the [MIT License](LICENSE). Written content (skills, commands, agents, prompts, templates, checklists, docs) under [CC BY 4.0](LICENSE-CONTENT.md).
