#!/usr/bin/env python3
"""Data contracts for every scm-agent-skills script, and a validator for your own exports.

Part of scm-agent-skills (MIT). Standard library only.

Use this before pointing a skill or the local connector at a real ERP, WMS, TMS or P2P export:
  python validate_data_contract.py --list
  python validate_data_contract.py --contract invoice_lines --input my_export.csv
  python validate_data_contract.py --contract invoice_lines --input my_export.csv --json

Checks: required columns present, values parse as the declared type, required values not blank,
duplicate keys. Optional columns are type-checked only when present.
Types: text, num, date (YYYY-MM-DD), datetime (YYYY-MM-DDTHH:MM), time (HH:MM), bool (yes/no/true/false/1/0).
"""
import argparse
import csv
import io
import json
from datetime import date, datetime

# name: (required {column: type}, optional {column: type}, key columns, consuming skill)
CONTRACTS = {
    "demand_history": ({"sku": "text", "period": "text", "actual": "num", "forecast": "num"}, {}, ["sku", "period"], "demand-forecasting"),
    "inventory_params": ({"sku": "text", "annual_demand": "num", "unit_cost": "num", "order_cost": "num", "holding_rate": "num",
                          "lead_time_days": "num", "daily_demand_std": "num"},
                         {"lead_time_std_days": "num", "service_level": "num", "demand_cv": "num"}, ["sku"], "inventory-optimization"),
    "sop_plan": ({"family": "text", "period": "text", "statistical": "num", "sales_input": "num", "marketing_input": "num",
                  "consensus": "num", "capacity": "num"}, {"override_reason": "text", "actual": "num"}, ["family", "period"], "sop-consensus-planning"),
    "spend_lines": ({"supplier": "text", "description": "text", "amount": "num"},
                    {"business_unit": "text", "po_number": "text", "category": "text"}, [], "spend-analysis"),
    "should_cost_bom": ({"component": "text", "kind": "text", "qty": "num", "unit_rate": "num"}, {}, ["component"], "should-cost-tco"),
    "tco_options": ({"option": "text", "unit_price": "num", "annual_volume": "num", "freight_per_unit": "num", "duty_pct": "num",
                     "lead_time_days": "num", "holding_rate": "num", "defect_rate": "num", "cost_per_defect": "num"}, {}, ["option"], "should-cost-tco"),
    "bids": ({"supplier": "text", "price": "num"}, {"quality": "num", "delivery": "num", "risk": "num", "sustainability": "num"},
             ["supplier"], "sourcing-event-evaluation"),
    "supplier_onboarding": ({"supplier": "text", "tier": "text", "bank_verified": "bool", "sanctions_screened": "bool", "sanctions_hit": "bool",
                             "adverse_media": "text", "questionnaire_pct": "num", "financial_score": "num", "security_assessment": "text",
                             "data_access": "bool"},
                            {"tax_id": "text", "certificate_expiry": "date", "insurance_expiry": "date"}, ["supplier"], "supplier-onboarding-due-diligence"),
    "supplier_deliveries": ({"supplier": "text", "po_line": "text", "promised_date": "date", "delivered_date": "date", "qty_ordered": "num",
                             "qty_received": "num", "qty_rejected": "num", "po_price": "num", "invoice_price": "num"}, {}, ["po_line"],
                            "supplier-performance-scorecard"),
    "requisitions": ({"req_id": "text", "date": "date", "requester": "text", "supplier": "text", "category": "text", "amount": "num",
                      "approver_level": "num", "contract_supplier": "bool"}, {}, ["req_id"], "requisition-to-po-compliance"),
    "invoice_lines": ({"invoice_id": "text", "supplier": "text", "invoice_number": "text", "invoice_date": "date", "po_id": "text", "line": "text",
                       "po_qty": "num", "po_price": "num", "received_qty": "num", "inv_qty": "num", "inv_price": "num"}, {},
                      ["invoice_id", "line"], "invoice-three-way-match"),
    "lane_rates": ({"lane": "text", "carrier": "text", "mode": "text", "rate_per_kg": "num", "min_charge": "num", "transit_days": "num",
                    "on_time_pct": "num"}, {}, ["lane", "carrier"], "carrier-selection-planning"),
    "shipments_plan": ({"shipment_id": "text", "lane": "text", "weight_kg": "num", "max_transit_days": "num"}, {}, ["shipment_id"],
                       "carrier-selection-planning"),
    "freight_invoices": ({"invoice_id": "text", "carrier": "text", "shipment_id": "text", "lane": "text", "weight_kg": "num",
                          "billed_linehaul": "num", "billed_fuel": "num", "billed_accessorial": "num", "pod": "bool"},
                         {"accessorial_code": "text"}, ["invoice_id"], "freight-invoice-audit"),
    "freight_contracts": ({"carrier": "text", "lane": "text", "rate_per_kg": "num", "min_charge": "num", "fuel_pct": "num"},
                          {"approved_accessorials": "text"}, ["carrier", "lane"], "freight-invoice-audit"),
    "shipment_tracking": ({"shipment_id": "text", "customer": "text", "priority": "num", "value": "num", "planned_eta": "datetime",
                           "current_eta": "datetime", "last_event_time": "datetime", "status": "text"}, {"hold_reason": "text"},
                          ["shipment_id"], "shipment-exception-management"),
    "trade_lines": ({"shipment_id": "text", "line": "text", "hs_code": "text", "description": "text", "origin_country": "text",
                     "destination_country": "text", "incoterm": "text", "declared_value": "num", "currency": "text", "quantity": "num",
                     "uom": "text", "party_screened": "bool"}, {"duty_rate_pct": "num"}, ["shipment_id", "line"], "customs-trade-compliance"),
    "orders": ({"order_id": "text", "customer": "text", "priority": "num", "sku": "text", "qty": "num", "requested_date": "date"}, {},
               ["order_id"], "order-exception-management"),
    "inventory_position": ({"sku": "text", "on_hand": "num", "allocated": "num"}, {"inbound_qty": "num", "inbound_date": "date"}, ["sku"],
                           "order-exception-management"),
    "asn_receipts": ({"asn_id": "text", "po_id": "text", "sku": "text", "asn_qty": "num", "received_qty": "num", "damaged_qty": "num",
                      "arrival_time": "datetime"}, {"lot": "text", "expiry_date": "date", "putaway_time": "datetime"}, ["asn_id", "sku"],
                     "receiving-putaway-control"),
    "cycle_counts": ({"location": "text", "sku": "text", "abc_class": "text", "system_qty": "num", "counted_qty": "num", "unit_cost": "num"}, {},
                     ["location", "sku"], "cycle-count-variance"),
    "wave_orders": ({"order_id": "text", "lines": "num", "carrier": "text", "cutoff": "time", "zone": "text", "priority": "num"}, {},
                    ["order_id"], "wave-pick-ship-planning"),
    "returns": ({"rma": "text", "sku": "text", "reason": "text", "condition": "text", "days_since_purchase": "num", "unit_cost": "num",
                 "resale_value": "num", "vendor_rtv_eligible": "bool"}, {}, ["rma"], "returns-disposition"),
    "supplier_risk": ({"supplier": "text", "category": "text", "annual_spend": "num", "single_source": "bool", "country_risk": "num",
                       "financial_risk": "num", "otif_pct": "num", "cyber_risk": "num", "esg_issue": "bool", "alt_suppliers_qualified": "num"}, {},
                      ["supplier"], "supplier-risk-monitoring"),
    "commodity_index": ({"commodity": "text", "month": "text", "index": "num"}, {}, ["commodity", "month"], "market-intelligence-brief"),
    "order_lines_kpi": ({"order_id": "text", "line": "text", "qty_ordered": "num", "qty_shipped": "num", "promised_date": "date",
                         "delivered_date": "date", "damaged": "bool", "invoice_error": "bool"}, {}, ["order_id", "line"], "scm-kpi-reporting"),
    "ai_use_cases": ({"use_case": "text", "workflow": "text", "annual_value_estimate": "num", "data_readiness": "num", "feasibility": "num",
                      "risk": "num", "autonomy": "text"}, {"pattern": "text"}, ["use_case"], "scm-ai-opportunity-scan"),
    "roi_scenarios": ({"scenario": "text", "annual_cases": "num", "minutes_baseline": "num", "minutes_with_ai": "num",
                       "loaded_cost_per_hour": "num", "success_rate": "num", "error_rate_baseline": "num", "error_rate_with_ai": "num",
                       "cost_per_error": "num", "build_cost": "num", "run_cost_per_case": "num", "annual_platform_cost": "num"}, {},
                      ["scenario"], "scm-ai-evaluation-roi"),
}

BOOLS = {"yes", "no", "y", "n", "true", "false", "1", "0"}


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)


def parses(value, kind):
    v = str(value).strip()
    try:
        if kind == "num":
            float(v.replace(",", ""))
        elif kind == "date":
            date.fromisoformat(v)
        elif kind == "datetime":
            datetime.fromisoformat(v)
        elif kind == "time":
            datetime.strptime(v, "%H:%M")
        elif kind == "bool":
            return v.lower() in BOOLS
        return True
    except ValueError:
        return False


def validate(contract, header, rows, max_examples=5):
    required, optional, keys, skill = CONTRACTS[contract]
    issues = []
    missing = [c for c in required if c not in header]
    if missing:
        issues.append({"type": "missing_columns", "columns": missing})
    for col, kind in list(required.items()) + [(c, k) for c, k in optional.items() if c in header]:
        if col not in header:
            continue
        blanks, bad = [], []
        for i, r in enumerate(rows, start=2):
            v = (r.get(col) or "").strip()
            if v == "":
                if col in required and kind != "text" or (col in required and col in keys):
                    blanks.append(i)
                continue
            if kind != "text" and not parses(v, kind):
                bad.append((i, v))
        if blanks:
            issues.append({"type": "blank_required", "column": col, "count": len(blanks), "rows": blanks[:max_examples]})
        if bad:
            issues.append({"type": "type_error", "column": col, "expected": kind, "count": len(bad), "examples": bad[:max_examples]})
    if keys and all(k in header for k in keys):
        seen, dupes = {}, []
        for i, r in enumerate(rows, start=2):
            k = tuple((r.get(c) or "").strip() for c in keys)
            if k in seen:
                dupes.append({"key": k, "rows": [seen[k], i]})
            seen.setdefault(k, i)
        if dupes:
            issues.append({"type": "duplicate_key", "key_columns": keys, "count": len(dupes), "examples": dupes[:max_examples]})
    return {"contract": contract, "consumed_by_skill": skill, "rows": len(rows), "columns": header,
            "status": "PASS" if not issues else "FAIL", "issues": issues,
            "label": "FACT: structural checks only. Whether the values are correct for your business is UNKNOWN to this script"}


def describe(contract):
    required, optional, keys, skill = CONTRACTS[contract]
    return {"contract": contract, "skill": skill, "required": required, "optional": optional, "key": keys}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--contract", choices=sorted(CONTRACTS))
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true", help="validate a deliberately broken sample")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.list:
        items = [describe(c) for c in sorted(CONTRACTS)]
        if a.json:
            print(json.dumps(items, indent=2))
        else:
            for d in items:
                print(f"{d['contract']} -> {d['skill']}: required {', '.join(d['required'])}" + (f"; optional {', '.join(d['optional'])}" if d["optional"] else ""))
        return
    if a.demo:
        sample = "invoice_id,supplier,invoice_number,invoice_date,po_id,line,po_qty,po_price,received_qty,inv_qty\nI-1,Acme,A1,2026-10-01,PO-1,1,10,5.0,10,10\nI-1,Acme,A1,2026/10/02,PO-1,1,ten,5.0,10,10\n"
        header, rows = load_rows(text=sample)
        res = validate("invoice_lines", header, rows)
    elif a.contract and a.input:
        header, rows = load_rows(a.input)
        res = validate(a.contract, header, rows)
    else:
        ap.error("use --list, --demo, or --contract NAME --input FILE")
    if a.json:
        print(json.dumps(res, indent=2, default=str))
    else:
        print(f"# Data contract check: {res['contract']} ({res['status']})\nLabel: {res['label']}\nRows {res['rows']} | consumed by {res['consumed_by_skill']}")
        for i in res["issues"]:
            print(f"- {i['type']}: " + json.dumps({k: v for k, v in i.items() if k != 'type'}, default=str))


if __name__ == "__main__":
    main()
