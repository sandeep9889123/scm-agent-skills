# SCM Connectors (`scm-connectors`)

A free, read-only local connector that gives any MCP-capable AI tool supply chain analysis over CSV data, plus the data contracts and the `scm-connector-setup` skill.

- **Cost to run:** $0. Python 3.10+ and the open-source MCP SDK (`pip install "mcp"`). No paid APIs, no cloud services, no network calls.
- **Data:** synthetic sample data in `data/` (all names and numbers are fictional), or your own CSV exports via `SCM_DATA_DIR`.
- **Safety:** all 30 tools are annotated read-only. The server never books, pays, posts, awards or messages anyone. `draft_approval_request` only formats a request for a human.

## Tools

| Group | Tools |
|---|---|
| Data | `list_datasets`, `describe_contract`, `read_dataset`, `validate_dataset` |
| Planning | `forecast_accuracy`, `inventory_policy`, `sop_consensus_check` |
| Procurement | `spend_cube`, `should_cost`, `tco_compare`, `bid_evaluation`, `supplier_onboarding_check`, `supplier_scorecard`, `po_policy_check`, `three_way_match` |
| Logistics | `carrier_selection`, `freight_audit`, `shipment_exceptions`, `trade_doc_check`, `order_exceptions` |
| Warehousing | `receiving_reconcile`, `cycle_count_variance`, `wave_plan`, `returns_triage` |
| Risk and intelligence | `supplier_risk_register`, `commodity_tracker` |
| AI ops | `kpi_pack`, `ai_opportunity_matrix`, `ai_roi`, `draft_approval_request` |

Every analysis tool accepts either a dataset name (from `data/` or `SCM_DATA_DIR`) or pasted `csv_text`. Long lists are cut to 60 items (set `SCM_MAX_ITEMS` to change).

The calculations are byte-identical copies of the skill scripts (`server/calc/`), kept in sync by `tools/sync_calc.py` and checked by `validate_plugins.py`.

## Quick start

```bash
pip install "mcp"                       # once
python server/scm_mcp_server.py --self-test
```

`--self-test` calls every tool on the sample data and prints `ok` or `FAIL` per tool. It works even before the MCP SDK is installed.

## Connect your AI tool

| Tool | Transport | How |
|---|---|---|
| Claude Code | stdio | Install this plugin from the marketplace; `.mcp.json` starts the server. Run `/mcp` to confirm. |
| Claude Desktop | stdio | Merge `config-examples/claude_desktop_config.json` into your Claude Desktop config and restart. |
| Codex CLI | stdio | Merge `config-examples/codex-config.toml` into `~/.codex/config.toml`. |
| Gemini CLI | stdio | Merge `config-examples/gemini-settings.json` into `~/.gemini/settings.json`. |
| Cursor | stdio | Copy `config-examples/cursor-mcp.json` to `.cursor/mcp.json`. |
| VS Code with Copilot | stdio | Copy `config-examples/vscode-copilot-mcp.json` to `.vscode/mcp.json`. |
| ChatGPT (developer mode) | HTTPS | See below. |

Replace `/ABSOLUTE/PATH/TO` with your clone location. On Windows use `python` or `py` instead of `python3`.

### ChatGPT

ChatGPT connects only to remote HTTPS MCP servers, through developer mode. Plan limits apply and change over time: at the time of writing, Plus and Pro accounts get read and fetch access only, while Business, Enterprise and Edu get full access. This connector is read-only, so read access is enough.

1. Start a free tunnel to your machine, for example Cloudflare's quick tunnel (no account needed): `cloudflared tunnel --url http://127.0.0.1:8765`. Note the `https://<name>.trycloudflare.com` address it prints.
2. Start the server and allow that host: `python server/scm_mcp_server.py --http --port 8765 --allow-host <name>.trycloudflare.com`
3. In ChatGPT: Settings, Apps and Connectors, Advanced settings, enable Developer mode; then create an app with the URL `https://<name>.trycloudflare.com/mcp`.
4. Stop the tunnel when you finish. A tunnel puts the server on the public internet: use it only with sample data or data your IT security team has approved.

The same HTTPS address also works as a custom connector in Claude on the web.

## Use your own data

1. Export CSVs from your ERP, WMS, TMS or P2P system with the columns in the contracts: `python skills/scm-connector-setup/scripts/validate_data_contract.py --list`
2. Validate each file: `python skills/scm-connector-setup/scripts/validate_data_contract.py --contract invoice_lines --input invoice_lines.csv`
3. Put the files in one folder named after the contracts (`invoice_lines.csv`, `spend_lines.csv` and so on) and start the server with `SCM_DATA_DIR=/path/to/folder`.

Typical SAP sources (verify in your system): EKKO and EKPO for purchase orders, MSEG for goods movements, RBKP and RSEG for invoices, LFA1 for the vendor master, MARD for stock by location. Treat any mapping as INFERENCE until your system owner confirms it.

## Enterprise connectors

Vendor MCP servers for ERP and procurement suites exist, but they usually need licences, company credentials and IT security review, so they are outside this free stack. Evaluate them separately; keep agents read-only and put approval gates in front of anything that writes.

## Regenerate the sample data

```bash
python tools/generate_sample_data.py   # from the repository root; deterministic, seed 42
```
