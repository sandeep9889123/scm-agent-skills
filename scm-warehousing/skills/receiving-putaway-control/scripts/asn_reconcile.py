#!/usr/bin/env python3
"""Receiving control: ASN vs received reconciliation, damage, shelf-life holds, dock-to-stock time.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  asn_id, po_id, sku, asn_qty, received_qty, damaged_qty, lot, expiry_date (YYYY-MM-DD or blank),
  arrival_time, putaway_time (ISO 8601, putaway blank if not yet put away)

Rules:
  discrepancy  = received_qty - asn_qty  (positive overage, negative shortage)
  within_tol   = |discrepancy| <= asn_qty * qty_tolerance
  quality hold = damaged_qty > 0, or remaining shelf life < min_shelf_life_days, or lot missing for dated stock
  dock_to_stock_hours = putaway_time - arrival_time
Receiving accuracy % = lines within tolerance and without damage / all lines.

Usage:
  python asn_reconcile.py --demo
  python asn_reconcile.py --input receipts.csv --as-of 2026-11-30 --min-shelf-life-days 120 --json
"""
import argparse
import csv
import io
import json
from datetime import date, datetime

DEMO_CSV = """asn_id,po_id,sku,asn_qty,received_qty,damaged_qty,lot,expiry_date,arrival_time,putaway_time
ASN-501,PO-100,SKU-A,500,500,0,L2401,2027-08-31,2026-11-29T07:10,2026-11-29T11:40
ASN-501,PO-100,SKU-B,200,190,0,L2402,2027-06-30,2026-11-29T07:10,2026-11-29T12:05
ASN-502,PO-101,SKU-C,120,124,0,L2410,2026-12-20,2026-11-29T09:30,2026-11-29T15:00
ASN-502,PO-101,SKU-D,80,80,6,L2411,2027-03-31,2026-11-29T09:30,
ASN-503,PO-102,SKU-E,1000,1000,0,,2027-01-15,2026-11-29T13:00,2026-11-30T08:20
ASN-504,PO-103,SKU-F,60,60,0,L2420,,2026-11-29T14:00,2026-11-29T16:00
"""
DEMO_AS_OF = "2026-11-30"


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def analyze(rows, as_of=None, qty_tolerance=0.0, min_shelf_life_days=90):
    today = date.fromisoformat(as_of) if as_of else date.today()
    lines, d2s = [], []
    for r in rows:
        asn, rec, dmg = num(r["asn_qty"]), num(r["received_qty"]), num(r["damaged_qty"])
        disc = rec - asn
        within = abs(disc) <= asn * qty_tolerance
        holds, flags = [], []
        if disc > 0 and not within:
            flags.append(f"overage {disc:.0f}")
        if disc < 0 and not within:
            flags.append(f"shortage {abs(disc):.0f}")
        if dmg > 0:
            holds.append(f"{dmg:.0f} damaged")
        exp = (r.get("expiry_date") or "").strip()
        if exp:
            life = (date.fromisoformat(exp) - today).days
            if life < min_shelf_life_days:
                holds.append(f"shelf life {life} days below {min_shelf_life_days}")
            if not (r.get("lot") or "").strip():
                holds.append("lot number missing for dated stock")
        hours = None
        if (r.get("putaway_time") or "").strip():
            hours = (datetime.fromisoformat(r["putaway_time"].strip()) - datetime.fromisoformat(r["arrival_time"].strip())).total_seconds() / 3600
            d2s.append(hours)
        else:
            flags.append("not yet put away")
        lines.append({"asn_id": r["asn_id"], "po_id": r["po_id"], "sku": r["sku"], "asn_qty": asn, "received_qty": rec,
                      "discrepancy": disc, "within_tolerance": within, "quality_holds": holds, "flags": flags,
                      "dock_to_stock_hours": None if hours is None else round(hours, 1),
                      "route_to": "quality team" if holds else ("buyer / supplier" if not within else "none")})
    accurate = sum(1 for l in lines if l["within_tolerance"] and not any("damaged" in h for h in l["quality_holds"]))
    return {
        "skill": "receiving-putaway-control",
        "label": "FACT: computed from receipt and ASN fields",
        "as_of": str(today),
        "parameters": {"qty_tolerance": qty_tolerance, "min_shelf_life_days": min_shelf_life_days},
        "summary": {"lines": len(lines), "receiving_accuracy_pct": round(accurate / len(lines) * 100, 1) if lines else None,
                    "lines_on_quality_hold": sum(1 for l in lines if l["quality_holds"]),
                    "avg_dock_to_stock_hours": round(sum(d2s) / len(d2s), 1) if d2s else None,
                    "max_dock_to_stock_hours": round(max(d2s), 1) if d2s else None},
        "lines": lines,
        "note": "Draft receiving report. Posting receipts with discrepancies, releasing quality holds and supplier chargebacks need the buyer or quality team's approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Receiving reconciliation", f"Label: {res['label']}", f"As of {res['as_of']}", "",
           f"Lines {s['lines']} | Receiving accuracy {s['receiving_accuracy_pct']}% | On hold {s['lines_on_quality_hold']} | "
           f"Dock-to-stock avg {s['avg_dock_to_stock_hours']}h, max {s['max_dock_to_stock_hours']}h", "",
           "| ASN | PO | SKU | ASN qty | Received | Discrepancy | Holds | Flags | Dock-to-stock h | Route to |", "|---|---|---|---|---|---|---|---|---|---|"]
    for l in res["lines"]:
        out.append(f"| {l['asn_id']} | {l['po_id']} | {l['sku']} | {l['asn_qty']:.0f} | {l['received_qty']:.0f} | {l['discrepancy']:+.0f} | "
                   f"{'; '.join(l['quality_holds']) or 'none'} | {'; '.join(l['flags']) or 'none'} | {l['dock_to_stock_hours']} | {l['route_to']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--as-of")
    ap.add_argument("--qty-tolerance", type=float, default=0.0)
    ap.add_argument("--min-shelf-life-days", type=int, default=90)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.as_of or (DEMO_AS_OF if a.demo else None), a.qty_tolerance, a.min_shelf_life_days)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
