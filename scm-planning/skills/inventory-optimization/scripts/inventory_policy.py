#!/usr/bin/env python3
"""Inventory policy calculator: ABC/XYZ, EOQ, safety stock, reorder point.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  sku, annual_demand, unit_cost, order_cost, holding_rate, lead_time_days, daily_demand_std
Optional: lead_time_std_days, service_level (0-1), demand_cv

Formulas (outputs are FACT given the inputs; the normal-demand model is an ASSUMPTION):
  d    = annual_demand / 365
  EOQ  = sqrt(2 * D * S / (unit_cost * holding_rate))
  z    = inverse normal of the cycle service level
  SS   = z * sqrt(LT * sd_d^2 + d^2 * sd_LT^2)
  ROP  = d * LT + SS
  ABC  = by cumulative annual value share: A up to 80%, B up to 95%, C remainder
  XYZ  = by demand_cv: X < 0.5, Y < 1.0, Z otherwise (only if demand_cv given)

Usage:
  python inventory_policy.py --demo
  python inventory_policy.py --input items.csv --service-level 0.97 --json
"""
import argparse
import csv
import io
import json
import math
from statistics import NormalDist

DEMO_CSV = """sku,annual_demand,unit_cost,order_cost,holding_rate,lead_time_days,daily_demand_std,lead_time_std_days,service_level,demand_cv
P-100,40000,12.0,80,0.25,10,30,2,0.98,0.3
P-200,7300,45.0,120,0.25,21,8,5,0.95,0.6
P-300,1825,250.0,150,0.20,30,2,7,0.95,1.2
P-400,18250,3.5,60,0.30,7,20,1,0.90,0.4
P-500,730,900.0,200,0.20,45,1,10,0.99,1.5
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


def analyze(rows, service_level=0.95):
    items = []
    for r in rows:
        D = num(r["annual_demand"])
        c = num(r["unit_cost"])
        S = num(r["order_cost"])
        h = num(r["holding_rate"])
        LT = num(r["lead_time_days"])
        sd = num(r["daily_demand_std"])
        sd_lt = num(r.get("lead_time_std_days"), 0.0)
        sl = num(r.get("service_level"), 0.0) or service_level
        d = D / 365.0
        H = c * h
        eoq = math.sqrt(2 * D * S / H) if H > 0 else None
        z = NormalDist().inv_cdf(sl)
        ss = z * math.sqrt(LT * sd ** 2 + (d ** 2) * (sd_lt ** 2))
        rop = d * LT + ss
        avg_inv_units = (eoq / 2 if eoq else 0) + ss
        items.append({
            "sku": r["sku"].strip(),
            "annual_value": round(D * c, 2),
            "daily_demand": round(d, 2),
            "service_level": sl,
            "z": round(z, 3),
            "eoq_units": None if eoq is None else round(eoq, 1),
            "safety_stock_units": round(ss, 1),
            "reorder_point_units": round(rop, 1),
            "avg_inventory_value": round(avg_inv_units * c, 2),
            "annual_holding_cost": round(avg_inv_units * c * h, 2),
            "orders_per_year": None if not eoq else round(D / eoq, 1),
            "demand_cv": num(r.get("demand_cv"), -1),
        })
    total_value = sum(i["annual_value"] for i in items) or 1
    cumulative = 0.0
    for i in sorted(items, key=lambda x: -x["annual_value"]):
        cumulative += i["annual_value"]
        share = cumulative / total_value
        prior_share = (cumulative - i["annual_value"]) / total_value
        i["abc"] = "A" if prior_share < 0.80 else ("B" if prior_share < 0.95 else "C")
        i["cumulative_value_share_pct"] = round(share * 100, 1)
    for i in items:
        cv = i.pop("demand_cv")
        i["xyz"] = None if cv < 0 else ("X" if cv < 0.5 else ("Y" if cv < 1.0 else "Z"))
    items.sort(key=lambda x: -x["annual_value"])
    return {
        "skill": "inventory-optimization",
        "label": "FACT: computed from inputs. ASSUMPTION: normally distributed demand and lead time, cycle service level",
        "totals": {
            "skus": len(items),
            "annual_value": round(total_value, 2),
            "avg_inventory_value": round(sum(i["avg_inventory_value"] for i in items), 2),
            "annual_holding_cost": round(sum(i["annual_holding_cost"] for i in items), 2),
        },
        "items": items,
        "note": "Draft policy. Changing ERP reorder points, safety stock or order quantities requires planner approval.",
    }


def to_markdown(res):
    t = res["totals"]
    out = [
        "# Inventory policy report",
        f"Label: {res['label']}",
        "",
        f"SKUs {t['skus']} | Annual value {t['annual_value']} | Avg inventory value {t['avg_inventory_value']} | Holding cost {t['annual_holding_cost']}",
        "",
        "| SKU | ABC | XYZ | Annual value | SL | EOQ | Safety stock | ROP | Avg inv value |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for i in res["items"]:
        out.append(
            f"| {i['sku']} | {i['abc']} | {i['xyz']} | {i['annual_value']} | {i['service_level']} | {i['eoq_units']} | "
            f"{i['safety_stock_units']} | {i['reorder_point_units']} | {i['avg_inventory_value']} |"
        )
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--service-level", type=float, default=0.95, help="default when a row has none")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.service_level)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
