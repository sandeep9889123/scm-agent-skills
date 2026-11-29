#!/usr/bin/env python3
"""Three-way match of invoice lines to purchase order and goods receipt, plus duplicate screening.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  invoice_id, supplier, invoice_number, invoice_date, po_id, line, po_qty, po_price, received_qty, inv_qty, inv_price

Line status (first rule that applies):
  NO_RECEIPT         received_qty = 0
  QTY_OVER_RECEIPT   inv_qty > received_qty * (1 + qty_tol)
  QTY_OVER_PO        inv_qty > po_qty * (1 + qty_tol)
  PRICE_VARIANCE     |inv_price - po_price| / po_price > price_tol
  MATCH              otherwise
Duplicate suspects: same supplier and invoice_number under different invoice_id, or same supplier,
  invoice_date and invoice total under different invoice_id.
Exception value = inv_qty * inv_price - min(inv_qty, received_qty) * po_price (amount at risk if paid as billed).

Usage:
  python three_way_match.py --demo
  python three_way_match.py --input invoice_lines.csv --price-tol 0.02 --qty-tol 0 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict

DEMO_CSV = """invoice_id,supplier,invoice_number,invoice_date,po_id,line,po_qty,po_price,received_qty,inv_qty,inv_price
INV-1,Alpha Components,A-5501,2026-10-03,PO-100,1,100,12.00,100,100,12.00
INV-1,Alpha Components,A-5501,2026-10-03,PO-100,2,50,8.00,50,50,8.00
INV-2,Beta Castings,B-778,2026-10-04,PO-101,1,200,55.00,200,200,57.20
INV-3,Gamma Plastics,G-1209,2026-10-05,PO-102,1,1000,2.50,800,1000,2.50
INV-4,Delta Freight,D-301,2026-10-06,PO-103,1,1,950.00,0,1,950.00
INV-5,Alpha Components,A-5501,2026-10-09,PO-100,1,100,12.00,100,100,12.00
INV-5,Alpha Components,A-5501,2026-10-09,PO-100,2,50,8.00,50,50,8.00
INV-6,Epsilon Supplies,E-44,2026-10-10,PO-104,1,300,4.00,300,300,4.05
"""


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def analyze(rows, price_tol=0.02, qty_tol=0.0):
    lines = []
    inv_totals = defaultdict(float)
    inv_meta = {}
    for r in rows:
        po_q, po_p = num(r["po_qty"]), num(r["po_price"])
        rec, iq, ip = num(r["received_qty"]), num(r["inv_qty"]), num(r["inv_price"])
        if rec == 0:
            status = "NO_RECEIPT"
        elif iq > rec * (1 + qty_tol):
            status = "QTY_OVER_RECEIPT"
        elif iq > po_q * (1 + qty_tol):
            status = "QTY_OVER_PO"
        elif po_p and abs(ip - po_p) / po_p > price_tol:
            status = "PRICE_VARIANCE"
        else:
            status = "MATCH"
        exposure = iq * ip - min(iq, rec) * po_p
        route = {"NO_RECEIPT": "receiving / requester", "QTY_OVER_RECEIPT": "receiving", "QTY_OVER_PO": "buyer",
                 "PRICE_VARIANCE": "buyer", "MATCH": "payment run (after approval)"}[status]
        lines.append({"invoice_id": r["invoice_id"], "supplier": r["supplier"].strip(), "po_id": r["po_id"], "line": r["line"],
                      "status": status, "exception_value": round(exposure, 2) if status != "MATCH" else 0.0, "route_to": route})
        inv_totals[r["invoice_id"]] += iq * ip
        inv_meta[r["invoice_id"]] = (r["supplier"].strip(), r["invoice_number"].strip(), r["invoice_date"].strip())
    dupes = []
    ids = sorted(inv_meta)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            sa, na, da = inv_meta[a]
            sb, nb, db = inv_meta[b]
            if sa == sb and (na == nb or (da == db and round(inv_totals[a], 2) == round(inv_totals[b], 2))):
                dupes.append({"invoice_ids": [a, b], "supplier": sa, "reason": "same invoice number" if na == nb else "same date and total",
                              "amount_at_risk": round(inv_totals[b], 2)})
    per_invoice = defaultdict(list)
    for l in lines:
        per_invoice[l["invoice_id"]].append(l["status"])
    dupe_ids = {d["invoice_ids"][1] for d in dupes}
    touchless = [i for i, st in per_invoice.items() if all(s == "MATCH" for s in st) and i not in dupe_ids]
    return {
        "skill": "invoice-three-way-match",
        "label": "FACT: match results from the supplied lines and tolerances",
        "parameters": {"price_tolerance": price_tol, "qty_tolerance": qty_tol},
        "summary": {"invoices": len(per_invoice), "lines": len(lines),
                    "touchless_rate_pct": round(len(touchless) / len(per_invoice) * 100, 1) if per_invoice else None,
                    "exception_lines": sum(1 for l in lines if l["status"] != "MATCH"),
                    "exception_value": round(sum(l["exception_value"] for l in lines), 2),
                    "duplicate_suspects": len(dupes),
                    "duplicate_amount_at_risk": round(sum(d["amount_at_risk"] for d in dupes), 2)},
        "lines": lines,
        "duplicates": dupes,
        "note": "No invoice is posted, blocked, paid or disputed by this skill. Payment release follows the authority matrix; suspected fraud goes to treasury.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Three-way match", f"Label: {res['label']}", "",
           f"Invoices {s['invoices']} | Touchless {s['touchless_rate_pct']}% | Exception lines {s['exception_lines']} | "
           f"Exception value {s['exception_value']} | Duplicate suspects {s['duplicate_suspects']} ({s['duplicate_amount_at_risk']})", "",
           "| Invoice | Supplier | PO | Line | Status | Exception value | Route to |", "|---|---|---|---|---|---|---|"]
    for l in res["lines"]:
        out.append(f"| {l['invoice_id']} | {l['supplier']} | {l['po_id']} | {l['line']} | {l['status']} | {l['exception_value']} | {l['route_to']} |")
    for d in res["duplicates"]:
        out.append(f"\nDuplicate suspect: {d['invoice_ids']} ({d['supplier']}, {d['reason']}, {d['amount_at_risk']})")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--price-tol", type=float, default=0.02)
    ap.add_argument("--qty-tol", type=float, default=0.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.price_tol, a.qty_tol)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
