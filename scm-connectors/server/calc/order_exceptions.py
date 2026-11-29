#!/usr/bin/env python3
"""Order promising and exception triage: available-to-promise, priority allocation, inbound cover.

Part of scm-agent-skills (MIT). Standard library only.

Orders CSV columns:    order_id, customer, priority (1 high .. 3 low), sku, qty, requested_date
Inventory CSV columns: sku, on_hand, allocated, inbound_qty, inbound_date

Method:
  ATP now = on_hand - allocated
  Orders are allocated by priority, then requested date (a policy ASSUMPTION; change it if your
  allocation rules differ, for example fair-share).
  FULL           ATP covers the order
  PARTIAL        ATP covers part; remainder not covered by inbound in time
  INBOUND_COVER  shortfall covered by inbound arriving on or before requested_date
  BACKORDER      nothing available in time

Usage:
  python order_exceptions.py --demo
  python order_exceptions.py --input orders.csv --inventory inventory.csv --json
"""
import argparse
import csv
import io
import json
from datetime import date

DEMO_ORDERS = """order_id,customer,priority,sku,qty,requested_date
SO-1,MegaMart,1,SKU-A,300,2026-12-02
SO-2,CityPharma,1,SKU-B,120,2026-12-01
SO-3,HomeGoods,2,SKU-A,250,2026-12-03
SO-4,AutoParts Co,3,SKU-A,200,2026-12-04
SO-5,GlobalTech,2,SKU-B,100,2026-12-06
SO-6,MegaMart,2,SKU-C,50,2026-12-02
SO-7,HomeGoods,3,SKU-C,40,2026-12-10
"""
DEMO_INVENTORY = """sku,on_hand,allocated,inbound_qty,inbound_date
SKU-A,600,100,300,2026-12-05
SKU-B,150,50,200,2026-12-04
SKU-C,20,0,0,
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


def analyze(orders, inventory):
    inv = {}
    for r in inventory:
        d = (r.get("inbound_date") or "").strip()
        inv[r["sku"].strip()] = {"atp": num(r["on_hand"]) - num(r["allocated"]), "inbound": num(r.get("inbound_qty")),
                                 "inbound_date": date.fromisoformat(d) if d else None}
    queue = sorted(orders, key=lambda o: (int(num(o["priority"], 3)), o["requested_date"]))
    out = []
    for o in queue:
        sku, qty, req = o["sku"].strip(), num(o["qty"]), date.fromisoformat(o["requested_date"].strip())
        s = inv.get(sku, {"atp": 0, "inbound": 0, "inbound_date": None})
        from_stock = min(qty, max(s["atp"], 0))
        s["atp"] -= from_stock
        short = qty - from_stock
        from_inbound = 0.0
        if short > 0 and s["inbound"] > 0 and s["inbound_date"] and s["inbound_date"] <= req:
            from_inbound = min(short, s["inbound"])
            s["inbound"] -= from_inbound
        remaining = short - from_inbound
        if short == 0:
            status = "FULL"
        elif remaining == 0:
            status = "INBOUND_COVER"
        elif from_stock > 0 or from_inbound > 0:
            status = "PARTIAL"
        else:
            status = "BACKORDER"
        late_inbound = s["inbound_date"].isoformat() if (remaining > 0 and s["inbound_date"] and s["inbound"] > 0) else None
        out.append({"order_id": o["order_id"], "customer": o["customer"], "priority": int(num(o["priority"], 3)), "sku": sku,
                    "qty": qty, "from_stock": from_stock, "from_inbound": from_inbound, "uncovered": remaining, "status": status,
                    "next_inbound_after_request": late_inbound,
                    "options_draft": [] if status in ("FULL", "INBOUND_COVER") else
                    ["offer partial ship now and balance later", "propose new date from next inbound", "check substitute or alternate site", "escalate allocation decision"]})
    total_qty = sum(o["qty"] for o in out) or 1
    covered = sum(o["from_stock"] + o["from_inbound"] for o in out)
    return {
        "skill": "order-exception-management",
        "label": "FACT: ATP arithmetic on supplied inventory. ASSUMPTION: allocation by priority then requested date; inbound dates as reported",
        "summary": {"orders": len(out), "unit_fill_pct": round(covered / total_qty * 100, 1),
                    "by_status": {k: sum(1 for o in out if o["status"] == k) for k in ("FULL", "INBOUND_COVER", "PARTIAL", "BACKORDER")}},
        "orders": out,
        "note": "Draft promise plan. Re-allocating stock between customers, changing promise dates and customer communication need customer service or planner approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Order exception triage", f"Label: {res['label']}", "", f"Orders {s['orders']} | Unit fill {s['unit_fill_pct']}% | {s['by_status']}", "",
           "| Order | Customer | Pri | SKU | Qty | Stock | Inbound | Uncovered | Status |", "|---|---|---|---|---|---|---|---|---|"]
    for o in res["orders"]:
        out.append(f"| {o['order_id']} | {o['customer']} | {o['priority']} | {o['sku']} | {o['qty']:.0f} | {o['from_stock']:.0f} | {o['from_inbound']:.0f} | {o['uncovered']:.0f} | {o['status']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="orders CSV")
    ap.add_argument("--inventory", help="inventory CSV")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.demo:
        orders, inv = load_rows(text=DEMO_ORDERS), load_rows(text=DEMO_INVENTORY)
    elif a.input and a.inventory:
        orders, inv = load_rows(a.input), load_rows(a.inventory)
    else:
        ap.error("use --input ORDERS --inventory INVENTORY, or --demo")
    res = analyze(orders, inv)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
