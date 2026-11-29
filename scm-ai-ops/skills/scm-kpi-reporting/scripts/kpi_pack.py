#!/usr/bin/env python3
"""Supply chain KPI pack: OTIF, line fill rate, perfect order, inventory turns, DIO, DSO, DPO, cash-to-cash.

Part of scm-agent-skills (MIT). Standard library only.

Order lines CSV columns:
  order_id, line, qty_ordered, qty_shipped, promised_date, delivered_date, damaged (yes|no), invoice_error (yes|no)
Finance inputs (same period basis, for example trailing 12 months):
  --cogs, --revenue, --avg-inventory, --ar, --ap

Definitions (state them in every report so numbers are comparable):
  Line fill %      lines shipped in full / lines
  OTIF % (order)   orders where every line is on time (delivered <= promised) and in full
  Perfect order %  OTIF orders with no damaged line and no invoice error
  Turns            COGS / average inventory;  DIO = 365 / turns
  DSO = AR / revenue * 365;  DPO = AP / COGS * 365;  Cash-to-cash = DIO + DSO - DPO

Usage:
  python kpi_pack.py --demo
  python kpi_pack.py --input order_lines.csv --cogs 48e6 --revenue 64e6 --avg-inventory 9.6e6 --ar 8.8e6 --ap 6.1e6 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict
from datetime import date

DEMO_CSV = """order_id,line,qty_ordered,qty_shipped,promised_date,delivered_date,damaged,invoice_error
SO-1,1,10,10,2026-10-01,2026-10-01,no,no
SO-1,2,5,5,2026-10-01,2026-10-01,no,no
SO-2,1,20,18,2026-10-02,2026-10-02,no,no
SO-3,1,8,8,2026-10-03,2026-10-05,no,no
SO-4,1,12,12,2026-10-04,2026-10-04,yes,no
SO-5,1,6,6,2026-10-05,2026-10-05,no,yes
SO-6,1,30,30,2026-10-06,2026-10-06,no,no
SO-6,2,4,4,2026-10-06,2026-10-06,no,no
SO-7,1,9,9,2026-10-07,2026-10-07,no,no
SO-8,1,15,15,2026-10-08,2026-10-09,no,no
"""
DEMO_FIN = {"cogs": 48_000_000, "revenue": 64_000_000, "avg_inventory": 9_600_000, "ar": 8_800_000, "ap": 6_100_000}


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def yes(v):
    return str(v).strip().lower() in ("yes", "y", "true", "1")


def analyze(rows, cogs=None, revenue=None, avg_inventory=None, ar=None, ap=None):
    orders = defaultdict(lambda: {"otif": True, "clean": True})
    full_lines = 0
    for r in rows:
        in_full = num(r["qty_shipped"]) >= num(r["qty_ordered"])
        on_time = date.fromisoformat(r["delivered_date"].strip()) <= date.fromisoformat(r["promised_date"].strip())
        full_lines += in_full
        o = orders[r["order_id"]]
        o["otif"] = o["otif"] and in_full and on_time
        o["clean"] = o["clean"] and not yes(r.get("damaged")) and not yes(r.get("invoice_error"))
    n_orders = len(orders) or 1
    otif = sum(o["otif"] for o in orders.values()) / n_orders * 100
    perfect = sum(o["otif"] and o["clean"] for o in orders.values()) / n_orders * 100
    res = {"skill": "scm-kpi-reporting",
           "label": "FACT: computed from order lines and finance inputs supplied; definitions stated below",
           "service": {"orders": len(orders), "lines": len(rows),
                       "line_fill_pct": round(full_lines / (len(rows) or 1) * 100, 1),
                       "otif_pct": round(otif, 1), "perfect_order_pct": round(perfect, 1)},
           "working_capital": None,
           "definitions": {"otif": "order level, every line on time and in full", "line_fill": "lines shipped in full / lines",
                           "perfect_order": "OTIF and no damage and no invoice error", "dio": "365 / (COGS / average inventory)"}}
    if all(v for v in (cogs, revenue, avg_inventory, ar, ap)):
        turns = cogs / avg_inventory
        dio, dso, dpo = 365 / turns, ar / revenue * 365, ap / cogs * 365
        res["working_capital"] = {"inventory_turns": round(turns, 2), "dio_days": round(dio, 1), "dso_days": round(dso, 1),
                                  "dpo_days": round(dpo, 1), "cash_to_cash_days": round(dio + dso - dpo, 1)}
    else:
        res["working_capital"] = "UNKNOWN: finance inputs not supplied"
    res["note"] = "Draft KPI pack. Publishing KPIs to leadership or changing targets needs the KPI owner's sign-off."
    return res


def to_markdown(res):
    s = res["service"]
    out = ["# Supply chain KPI pack", f"Label: {res['label']}", "",
           f"Orders {s['orders']} | Lines {s['lines']} | Line fill {s['line_fill_pct']}% | OTIF {s['otif_pct']}% | Perfect order {s['perfect_order_pct']}%"]
    wc = res["working_capital"]
    if isinstance(wc, dict):
        out.append(f"Turns {wc['inventory_turns']} | DIO {wc['dio_days']} | DSO {wc['dso_days']} | DPO {wc['dpo_days']} | Cash-to-cash {wc['cash_to_cash_days']} days")
    else:
        out.append(wc)
    out += ["", "Definitions: " + "; ".join(f"{k}: {v}" for k, v in res["definitions"].items()), "", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    for f in ("cogs", "revenue", "avg-inventory", "ar", "ap"):
        ap.add_argument(f"--{f}", type=float)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    fin = dict(DEMO_FIN) if a.demo else {}
    for k in ("cogs", "revenue", "avg_inventory", "ar", "ap"):
        if getattr(a, k) is not None:
            fin[k] = getattr(a, k)
    res = analyze(rows, **fin)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
