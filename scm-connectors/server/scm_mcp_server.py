#!/usr/bin/env python3
"""scm-agent-skills local connector: a read-only MCP server over CSV supply chain data.

Free to run: Python + the open-source MCP SDK (pip install "mcp"). No paid APIs, no network calls.

What it exposes
  * Dataset tools: list_datasets, describe_contract, read_dataset, validate_dataset
  * 25 analysis tools that wrap the skill scripts (same code, vendored in ./calc)
  * draft_approval_request: formats an approval request. It never sends, books, pays or posts anything.
Every tool is annotated read-only. Agents get facts and drafts; people approve actions.

Data
  Defaults to ../data (synthetic sample data). Point SCM_DATA_DIR at a folder of your own CSV exports
  that follow the contracts in calc/validate_data_contract.py. Every analysis tool also accepts csv_text.

Run
  python scm_mcp_server.py                       # stdio, for Claude Code, Claude Desktop, Codex, Gemini CLI, Cursor, Copilot
  python scm_mcp_server.py --http --port 8765    # streamable HTTP at http://127.0.0.1:8765/mcp
  python scm_mcp_server.py --http --allow-host YOUR-TUNNEL-HOST   # behind a tunnel for ChatGPT developer mode
  python scm_mcp_server.py --self-test           # call every tool locally and report

Works with mcp >= 2 (MCPServer) and mcp 1.x (FastMCP).
"""
import argparse
import csv
import importlib.util
import io
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CALC_DIR = HERE / "calc"
DATA_DIR = Path(os.environ.get("SCM_DATA_DIR", HERE.parent / "data")).resolve()
MAX_ITEMS = int(os.environ.get("SCM_MAX_ITEMS", "60"))

_MODULES = {}


def calc(name):
    """Load a vendored calculation module by file name (no package install needed)."""
    if name not in _MODULES:
        spec = importlib.util.spec_from_file_location(f"scm_calc_{name}", CALC_DIR / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _MODULES[name] = mod
    return _MODULES[name]


CONTRACTS = calc("validate_data_contract").CONTRACTS


def _rows(dataset, csv_text=None):
    if csv_text:
        return list(csv.DictReader(io.StringIO(csv_text.strip())))
    if dataset not in CONTRACTS:
        raise ValueError(f"unknown dataset '{dataset}'. Known: {', '.join(sorted(CONTRACTS))}")
    path = DATA_DIR / f"{dataset}.csv"
    if not path.exists():
        raise ValueError(f"dataset file not found: {path.name} in {DATA_DIR}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _trim(result, max_items=None):
    """Keep responses small enough for any client: long lists are cut with a note."""
    limit = max_items or MAX_ITEMS
    if isinstance(result, dict):
        out = {}
        for k, v in result.items():
            if isinstance(v, list) and len(v) > limit:
                out[k] = v[:limit]
                out[f"{k}_truncated"] = f"showing {limit} of {len(v)}; filter the data or pass csv_text for a subset"
            else:
                out[k] = v
        return out
    return result


def _envelope(result, source):
    if isinstance(result, dict):
        result.setdefault("governance", "Read-only analysis. Any action it suggests is a draft that needs the named human approver.")
        result["data_source"] = source
    return _trim(result)


# ---------------------------------------------------------------- server setup
try:  # mcp >= 2
    from mcp.server.mcpserver import MCPServer as _Server
    MCP_V2 = True
except ImportError:  # mcp 1.x
    try:
        from mcp.server.fastmcp import FastMCP as _Server
        MCP_V2 = False
    except ImportError:  # SDK not installed: --self-test still works
        _Server = None
        MCP_V2 = None

try:
    from mcp.types import ToolAnnotations
    READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
except ImportError:
    READ_ONLY = None

INSTRUCTIONS = (
    "Supply chain analysis tools over CSV data (sample data unless the user configured their own). "
    "All tools are read-only. Label results: numbers computed by a tool are FACT about the data supplied; "
    "parameters you choose are ASSUMPTION; projections are ESTIMATE; missing inputs are UNKNOWN. "
    "Never claim an order, payment, award, dispute, adjustment or customer message was executed: "
    "use draft_approval_request and name the human approver."
)


class _NoServer:
    def tool(self, *a, **k):
        return lambda f: f


mcp = _Server(name="scm-agent-skills", instructions=INSTRUCTIONS) if _Server else _NoServer()
TOOLS = {}


def tool(fn):
    TOOLS[fn.__name__] = fn
    if READ_ONLY is not None and _Server is not None:
        return mcp.tool(annotations=READ_ONLY)(fn)
    return mcp.tool()(fn)


def _src(dataset, csv_text):
    return "csv_text supplied by caller" if csv_text else f"{DATA_DIR.name}/{dataset}.csv"


# ---------------------------------------------------------------- dataset tools
@tool
def list_datasets() -> dict:
    """List the CSV datasets available to the connector, with row counts and the skill each one feeds."""
    items = []
    for name in sorted(CONTRACTS):
        path = DATA_DIR / f"{name}.csv"
        rows = None
        if path.exists():
            with open(path, newline="", encoding="utf-8-sig") as f:
                rows = max(sum(1 for _ in f) - 1, 0)
        items.append({"dataset": name, "rows": rows, "available": path.exists(), "skill": CONTRACTS[name][3]})
    return {"data_dir": str(DATA_DIR), "datasets": items,
            "note": "Sample data is synthetic and fictional unless SCM_DATA_DIR points to your own exports."}


@tool
def describe_contract(dataset: str) -> dict:
    """Show required and optional columns, types and key for a dataset contract."""
    if dataset not in CONTRACTS:
        raise ValueError(f"unknown dataset '{dataset}'. Known: {', '.join(sorted(CONTRACTS))}")
    return calc("validate_data_contract").describe(dataset)


@tool
def read_dataset(dataset: str, limit: int = 25, offset: int = 0, column: str = "", equals: str = "") -> dict:
    """Read rows from a dataset (read-only). Optional exact-match filter: column + equals."""
    rows = _rows(dataset)
    if column:
        rows = [r for r in rows if str(r.get(column, "")).strip() == equals.strip()]
    limit = max(1, min(int(limit), 200))
    return {"dataset": dataset, "total_matching": len(rows), "offset": offset, "rows": rows[offset:offset + limit]}


@tool
def validate_dataset(dataset: str, csv_text: str = "") -> dict:
    """Check a dataset (or pasted CSV checked against that dataset's contract) for missing columns, type errors and duplicate keys."""
    v = calc("validate_data_contract")
    if dataset not in CONTRACTS:
        raise ValueError(f"unknown dataset '{dataset}'. Known: {', '.join(sorted(CONTRACTS))}")
    if csv_text:
        header, rows = v.load_rows(text=csv_text.strip())
    else:
        header, rows = v.load_rows(str(DATA_DIR / f"{dataset}.csv"))
    return v.validate(dataset, header, rows)


# ---------------------------------------------------------------- planning
@tool
def forecast_accuracy(dataset: str = "demand_history", csv_text: str = "", wape_threshold: float = 30.0, alpha: float = 0.3) -> dict:
    """WAPE, MAPE, bias, tracking signal, forecast value added vs naive, SES baseline per SKU (skill: demand-forecasting)."""
    return _envelope(calc("forecast_metrics").analyze(_rows(dataset, csv_text), wape_threshold, alpha), _src(dataset, csv_text))


@tool
def inventory_policy(dataset: str = "inventory_params", csv_text: str = "", service_level: float = 0.95) -> dict:
    """ABC/XYZ, EOQ, safety stock and reorder point per SKU (skill: inventory-optimization)."""
    return _envelope(calc("inventory_policy").analyze(_rows(dataset, csv_text), service_level), _src(dataset, csv_text))


@tool
def sop_consensus_check(dataset: str = "sop_plan", csv_text: str = "", override_threshold: float = 10.0) -> dict:
    """Override size, undocumented overrides, demand vs capacity and consensus FVA (skill: sop-consensus-planning)."""
    return _envelope(calc("consensus_gap").analyze(_rows(dataset, csv_text), override_threshold), _src(dataset, csv_text))


# ---------------------------------------------------------------- procurement
@tool
def spend_cube(dataset: str = "spend_lines", csv_text: str = "", include_lines: bool = False) -> dict:
    """Classify spend, Pareto, fragmentation, tail spend, off-PO share and savings ranges (skill: spend-analysis)."""
    res = calc("spend_cube").analyze(_rows(dataset, csv_text))
    if not include_lines:
        res.pop("lines", None)
    return _envelope(res, _src(dataset, csv_text))


@tool
def should_cost(dataset: str = "should_cost_bom", csv_text: str = "", overhead_pct: float = 0.30, sga_pct: float = 0.08,
                margin_pct: float = 0.10, quoted_price: float = 0.0) -> dict:
    """Should-cost build-up from a bill of materials and conversion steps, with gap to quote (skill: should-cost-tco)."""
    res = calc("should_cost").analyze(_rows(dataset, csv_text), "should-cost", overhead_pct=overhead_pct, sga_pct=sga_pct,
                                      margin_pct=margin_pct, quoted_price=quoted_price or None)
    return _envelope(res, _src(dataset, csv_text))


@tool
def tco_compare(dataset: str = "tco_options", csv_text: str = "") -> dict:
    """Total cost of ownership per unit and per year across sourcing options (skill: should-cost-tco)."""
    return _envelope(calc("should_cost").analyze(_rows(dataset, csv_text), "tco"), _src(dataset, csv_text))


@tool
def bid_evaluation(dataset: str = "bids", csv_text: str = "", weights: str = "price=40,quality=25,delivery=20,risk=15", budget: float = 0.0) -> dict:
    """Weighted bid scoring with price normalization and a +/-10 point weight sensitivity check (skill: sourcing-event-evaluation)."""
    return _envelope(calc("bid_evaluation").analyze(_rows(dataset, csv_text), weights, budget or None), _src(dataset, csv_text))


@tool
def supplier_onboarding_check(dataset: str = "supplier_onboarding", csv_text: str = "", as_of: str = "2026-11-30") -> dict:
    """Due-diligence completeness and blockers per supplier; never approves (skill: supplier-onboarding-due-diligence)."""
    return _envelope(calc("onboarding_check").analyze(_rows(dataset, csv_text), as_of), _src(dataset, csv_text))


@tool
def supplier_scorecard(dataset: str = "supplier_deliveries", csv_text: str = "", grace_days: int = 0) -> dict:
    """On-time, in-full, OTIF, PPM, price variance and weighted score per supplier (skill: supplier-performance-scorecard)."""
    return _envelope(calc("supplier_scorecard").analyze(_rows(dataset, csv_text), grace_days), _src(dataset, csv_text))


@tool
def po_policy_check(dataset: str = "requisitions", csv_text: str = "", limits: str = "5000,25000,100000", window_days: int = 7) -> dict:
    """Delegation-of-authority, split-purchase and off-contract checks (skill: requisition-to-po-compliance)."""
    lim = tuple(float(x) for x in limits.split(","))
    return _envelope(calc("po_policy_check").analyze(_rows(dataset, csv_text), lim, window_days), _src(dataset, csv_text))


@tool
def three_way_match(dataset: str = "invoice_lines", csv_text: str = "", price_tol: float = 0.02, qty_tol: float = 0.0) -> dict:
    """Invoice vs PO vs receipt match status, exception value and duplicate suspects (skill: invoice-three-way-match)."""
    return _envelope(calc("three_way_match").analyze(_rows(dataset, csv_text), price_tol, qty_tol), _src(dataset, csv_text))


# ---------------------------------------------------------------- logistics
@tool
def carrier_selection(shipments_dataset: str = "shipments_plan", rates_dataset: str = "lane_rates", shipments_csv: str = "",
                      rates_csv: str = "", min_on_time: float = 90.0) -> dict:
    """Cheapest eligible carrier per shipment under transit and on-time constraints (skill: carrier-selection-planning)."""
    res = calc("carrier_selection").analyze(_rows(shipments_dataset, shipments_csv), _rows(rates_dataset, rates_csv), min_on_time)
    return _envelope(res, f"{_src(shipments_dataset, shipments_csv)} + {_src(rates_dataset, rates_csv)}")


@tool
def freight_audit(invoices_dataset: str = "freight_invoices", contracts_dataset: str = "freight_contracts", invoices_csv: str = "",
                  contracts_csv: str = "", tol_pct: float = 2.0) -> dict:
    """Re-rate freight invoices against contract, flag variances, accessorials, missing POD, duplicates (skill: freight-invoice-audit)."""
    res = calc("freight_audit").analyze(_rows(invoices_dataset, invoices_csv), _rows(contracts_dataset, contracts_csv), tol_pct)
    return _envelope(res, f"{_src(invoices_dataset, invoices_csv)} + {_src(contracts_dataset, contracts_csv)}")


@tool
def shipment_exceptions(dataset: str = "shipment_tracking", csv_text: str = "", as_of: str = "2026-11-30T09:00", stale_hours: float = 12.0) -> dict:
    """Delay, stale tracking, holds, severity and next-step category per shipment (skill: shipment-exception-management)."""
    return _envelope(calc("shipment_exceptions").analyze(_rows(dataset, csv_text), as_of, stale_hours), _src(dataset, csv_text))


@tool
def trade_doc_check(dataset: str = "trade_lines", csv_text: str = "") -> dict:
    """Pre-filing completeness and format checks on customs lines; never classifies or files (skill: customs-trade-compliance)."""
    return _envelope(calc("trade_doc_check").analyze(_rows(dataset, csv_text)), _src(dataset, csv_text))


@tool
def order_exceptions(orders_dataset: str = "orders", inventory_dataset: str = "inventory_position", orders_csv: str = "", inventory_csv: str = "") -> dict:
    """Available-to-promise allocation by priority with inbound cover and backorders (skill: order-exception-management)."""
    res = calc("order_exceptions").analyze(_rows(orders_dataset, orders_csv), _rows(inventory_dataset, inventory_csv))
    return _envelope(res, f"{_src(orders_dataset, orders_csv)} + {_src(inventory_dataset, inventory_csv)}")


# ---------------------------------------------------------------- warehousing
@tool
def receiving_reconcile(dataset: str = "asn_receipts", csv_text: str = "", as_of: str = "2026-11-30", min_shelf_life_days: int = 90) -> dict:
    """ASN vs received discrepancies, damage, shelf-life holds and dock-to-stock time (skill: receiving-putaway-control)."""
    return _envelope(calc("asn_reconcile").analyze(_rows(dataset, csv_text), as_of, 0.0, min_shelf_life_days), _src(dataset, csv_text))


@tool
def cycle_count_variance(dataset: str = "cycle_counts", csv_text: str = "", approval_threshold: float = 500.0) -> dict:
    """Count variances, inventory record accuracy, recounts and adjustments needing approval (skill: cycle-count-variance)."""
    return _envelope(calc("cycle_count").analyze(_rows(dataset, csv_text), approval_threshold=approval_threshold), _src(dataset, csv_text))


@tool
def wave_plan(dataset: str = "wave_orders", csv_text: str = "", start: str = "08:00", pickers: int = 6, lines_per_hour: float = 60.0,
              wave_max_lines: int = 200, pack_buffer_minutes: int = 30) -> dict:
    """Group orders into waves by carrier cut-off and flag cut-off risk (skill: wave-pick-ship-planning)."""
    res = calc("wave_planner").analyze(_rows(dataset, csv_text), start, pickers, lines_per_hour, wave_max_lines, pack_buffer_minutes)
    return _envelope(res, _src(dataset, csv_text))


@tool
def returns_triage(dataset: str = "returns", csv_text: str = "", restock_window_days: int = 30) -> dict:
    """Disposition by rule (restock, open box, RTV, liquidate, scrap) and recovery value (skill: returns-disposition)."""
    return _envelope(calc("returns_triage").analyze(_rows(dataset, csv_text), restock_window_days), _src(dataset, csv_text))


# ---------------------------------------------------------------- risk and intelligence
@tool
def supplier_risk_register(dataset: str = "supplier_risk", csv_text: str = "") -> dict:
    """Composite supplier risk score, exposure, single-source spend and category concentration (skill: supplier-risk-monitoring)."""
    return _envelope(calc("supplier_risk").analyze(_rows(dataset, csv_text)), _src(dataset, csv_text))


@tool
def commodity_tracker(dataset: str = "commodity_index", csv_text: str = "", cost_share: str = "") -> dict:
    """Month-on-month, 3-month and YoY index change, volatility and estimated cost impact (skill: market-intelligence-brief)."""
    return _envelope(calc("commodity_tracker").analyze(_rows(dataset, csv_text), cost_share or None), _src(dataset, csv_text))


# ---------------------------------------------------------------- AI ops
@tool
def kpi_pack(dataset: str = "order_lines_kpi", csv_text: str = "", cogs: float = 0.0, revenue: float = 0.0, avg_inventory: float = 0.0,
             ar: float = 0.0, ap: float = 0.0) -> dict:
    """OTIF, line fill, perfect order and, with finance inputs, turns, DIO, DSO, DPO, cash-to-cash (skill: scm-kpi-reporting)."""
    res = calc("kpi_pack").analyze(_rows(dataset, csv_text), cogs or None, revenue or None, avg_inventory or None, ar or None, ap or None)
    return _envelope(res, _src(dataset, csv_text))


@tool
def ai_opportunity_matrix(dataset: str = "ai_use_cases", csv_text: str = "") -> dict:
    """Place candidate SCM AI use cases by value and readiness, with governance gates (skill: scm-ai-opportunity-scan)."""
    return _envelope(calc("opportunity_matrix").analyze(_rows(dataset, csv_text)), _src(dataset, csv_text))


@tool
def ai_roi(dataset: str = "roi_scenarios", csv_text: str = "", discount_rate: float = 0.10) -> dict:
    """Labor and error savings, run cost, payback, 3-year NPV and cost per successful task by scenario (skill: scm-ai-evaluation-roi)."""
    return _envelope(calc("roi_calc").analyze(_rows(dataset, csv_text), discount_rate), _src(dataset, csv_text))


@tool
def draft_approval_request(action: str, approver: str, details: str, evidence: str = "", reversible: str = "unknown") -> dict:
    """Format a human approval request for a consequential action. Sends nothing and executes nothing."""
    text = "\n".join([
        "APPROVAL REQUEST (draft)",
        "STATUS: PENDING HUMAN APPROVAL",
        f"Action proposed: {action}",
        f"Approver: {approver}",
        f"Details: {details}",
        f"Evidence: {evidence or 'none attached (UNKNOWN)'}",
        f"Reversible: {reversible}",
        "This draft was prepared by an AI assistant. Nothing has been sent, booked, paid, posted or changed.",
    ])
    return {"status": "PENDING HUMAN APPROVAL", "request_markdown": text}


# ---------------------------------------------------------------- entry point
def self_test():
    ok = True
    for name, fn in TOOLS.items():
        try:
            if name == "describe_contract":
                fn("invoice_lines")
            elif name == "read_dataset":
                fn("spend_lines", limit=2)
            elif name == "validate_dataset":
                fn("invoice_lines")
            elif name == "draft_approval_request":
                fn("Release payment for INV-0001", "AP manager", "Matched within tolerance")
            else:
                fn()
            print(f"ok    {name}")
        except Exception as exc:  # noqa: BLE001
            ok = False
            print(f"FAIL  {name}: {exc}")
    print(f"{len(TOOLS)} tools, data dir {DATA_DIR}, MCP SDK {'v2' if MCP_V2 else ('v1' if MCP_V2 is False else 'not installed')}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--http", action="store_true", help="serve streamable HTTP instead of stdio")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--allow-host", action="append", default=[], help="extra Host header to accept, e.g. your tunnel hostname")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(0 if self_test() else 1)
    if _Server is None:
        sys.exit('MCP SDK not installed. Run: pip install "mcp"')
    if not a.http:
        mcp.run()
        return
    hosts = [f"{a.host}:*", "127.0.0.1:*", "localhost:*"] + a.allow_host
    if MCP_V2:
        from mcp.server.transport_security import TransportSecuritySettings
        sec = TransportSecuritySettings(allowed_hosts=hosts, allowed_origins=[f"https://{h}" for h in a.allow_host])
        mcp.run("streamable-http", host=a.host, port=a.port, transport_security=sec)
    else:
        mcp.settings.host, mcp.settings.port = a.host, a.port
        mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
