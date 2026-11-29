#!/usr/bin/env python3
"""Wave planning against carrier cut-offs: group orders, schedule waves, flag cut-off risk.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns: order_id, lines, carrier, cutoff (HH:MM), zone, priority (1 high .. 3 low)

Method:
  1. Sort orders by cut-off, then priority, then zone (orders for the earliest truck go first).
  2. Fill waves up to wave_max_lines without mixing cut-offs.
  3. Wave pick hours = lines / (pickers * lines_per_hour); waves run back to back from start time.
  4. Ready time = wave end + pack_buffer_minutes. AT_RISK when ready time is after the cut-off.
Pick rate and labor are inputs (ASSUMPTION unless taken from engineered standards or WMS history).

Usage:
  python wave_planner.py --demo
  python wave_planner.py --input orders.csv --start 07:00 --pickers 8 --lines-per-hour 70 --json
"""
import argparse
import csv
import io
import json
from datetime import datetime, timedelta

DEMO_CSV = """order_id,lines,carrier,cutoff,zone,priority
O-01,40,UPS,10:00,Z1,1
O-02,35,UPS,10:00,Z2,2
O-03,60,UPS,10:00,Z1,2
O-04,25,FedEx,10:30,Z3,1
O-05,80,FedEx,10:30,Z2,2
O-06,55,FedEx,10:30,Z1,3
O-07,90,LTL-RoadLink,15:00,Z3,2
O-08,70,LTL-RoadLink,15:00,Z2,3
O-09,120,LTL-RoadLink,15:00,Z1,3
O-10,45,UPS,10:00,Z3,3
"""


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def hm(text):
    return datetime.strptime(text.strip(), "%H:%M")


def analyze(rows, start="08:00", pickers=6, lines_per_hour=60.0, wave_max_lines=200, pack_buffer_minutes=30):
    orders = sorted(rows, key=lambda r: (hm(r["cutoff"]), int(r.get("priority") or 3), r.get("zone", "")))
    waves, cur = [], None
    for o in orders:
        lines = int(float(o["lines"]))
        if cur is None or cur["cutoff"] != o["cutoff"].strip() or cur["lines"] + lines > wave_max_lines:
            cur = {"wave": len(waves) + 1, "cutoff": o["cutoff"].strip(), "orders": [], "lines": 0, "zones": set()}
            waves.append(cur)
        cur["orders"].append(o["order_id"])
        cur["lines"] += lines
        cur["zones"].add(o.get("zone", ""))
    clock = hm(start)
    rate = pickers * lines_per_hour
    at_risk_orders = []
    for w in waves:
        hours = w["lines"] / rate
        w["start"] = clock.strftime("%H:%M")
        clock = clock + timedelta(hours=hours)
        w["pick_end"] = clock.strftime("%H:%M")
        ready = clock + timedelta(minutes=pack_buffer_minutes)
        w["ready"] = ready.strftime("%H:%M")
        slack = (hm(w["cutoff"]) - ready).total_seconds() / 60
        w["slack_minutes"] = round(slack)
        w["status"] = "AT_RISK" if slack < 0 else ("TIGHT" if slack < 30 else "OK")
        w["zones"] = sorted(w["zones"])
        if slack < 0:
            at_risk_orders += w["orders"]
    total_lines = sum(w["lines"] for w in waves)
    return {
        "skill": "wave-pick-ship-planning",
        "label": "FACT: schedule arithmetic. ASSUMPTION: pick rate, picker count and pack buffer",
        "parameters": {"start": start, "pickers": pickers, "lines_per_hour_per_picker": lines_per_hour,
                       "wave_max_lines": wave_max_lines, "pack_buffer_minutes": pack_buffer_minutes},
        "summary": {"orders": len(orders), "lines": total_lines, "waves": len(waves),
                    "pick_hours_needed": round(total_lines / rate, 2), "orders_at_risk": at_risk_orders},
        "waves": waves,
        "note": "Draft wave plan. Releasing waves, re-sequencing labor, substituting items for shorts and telling customers about missed cut-offs need supervisor approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Wave plan", f"Label: {res['label']}", "",
           f"Orders {s['orders']} | Lines {s['lines']} | Waves {s['waves']} | Pick hours {s['pick_hours_needed']} | At risk: {', '.join(s['orders_at_risk']) or 'none'}", "",
           "| Wave | Cut-off | Orders | Lines | Zones | Start | Pick end | Ready | Slack min | Status |", "|---|---|---|---|---|---|---|---|---|---|"]
    for w in res["waves"]:
        out.append(f"| {w['wave']} | {w['cutoff']} | {', '.join(w['orders'])} | {w['lines']} | {', '.join(w['zones'])} | {w['start']} | {w['pick_end']} | "
                   f"{w['ready']} | {w['slack_minutes']} | {w['status']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--start", default="08:00")
    ap.add_argument("--pickers", type=int, help="default 6 (demo 3)")
    ap.add_argument("--lines-per-hour", type=float, help="per picker, default 60 (demo 50)")
    ap.add_argument("--wave-max-lines", type=int, default=200)
    ap.add_argument("--pack-buffer-minutes", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    pickers = a.pickers or (3 if a.demo else 6)
    lph = a.lines_per_hour or (50.0 if a.demo else 60.0)
    res = analyze(rows, a.start, pickers, lph, a.wave_max_lines, a.pack_buffer_minutes)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
