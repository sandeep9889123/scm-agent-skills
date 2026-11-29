#!/usr/bin/env python3
"""Shipment exception triage: delay, stale tracking, holds, severity and next-step category.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  shipment_id, customer, priority (1 high, 2 medium, 3 low), value, planned_eta, current_eta,
  last_event_time, status (in_transit|delivered|held), hold_reason
Times are ISO 8601 (YYYY-MM-DDTHH:MM).

Rules (thresholds are parameters):
  delay_hours = current_eta - planned_eta
  stale       = as_of - last_event_time > stale_hours (tracking gone quiet)
  CRITICAL    held, or priority 1 with delay > 24h
  HIGH        delay > 24h, or priority 1 with delay > 4h, or priority 1 and stale
  MEDIUM      delay > 4h, or stale
  NONE        otherwise (delivered shipments are skipped)
Next-step categories are drafts for the coordinator: recovery options for approval, contact carrier,
monitor, or no action.

Usage:
  python shipment_exceptions.py --demo
  python shipment_exceptions.py --input shipments.csv --as-of 2026-11-30T09:00 --json
"""
import argparse
import csv
import io
import json
from datetime import datetime

DEMO_CSV = """shipment_id,customer,priority,value,planned_eta,current_eta,last_event_time,status,hold_reason
SH-101,MegaMart,1,85000,2026-11-30T14:00,2026-12-01T20:00,2026-11-30T07:30,in_transit,
SH-102,CityPharma,1,42000,2026-11-30T10:00,2026-11-30T16:00,2026-11-30T08:10,in_transit,
SH-103,HomeGoods,2,12000,2026-11-30T12:00,2026-11-30T13:00,2026-11-29T15:00,in_transit,
SH-104,AutoParts Co,2,30000,2026-12-01T09:00,2026-12-02T15:00,2026-11-30T06:00,in_transit,
SH-105,MegaMart,3,5000,2026-12-02T09:00,2026-12-02T09:00,2026-11-30T05:00,in_transit,
SH-106,GlobalTech,1,120000,2026-12-03T09:00,2026-12-03T09:00,2026-11-29T22:00,held,Customs document query
SH-107,CityPharma,2,9000,2026-11-29T10:00,2026-11-29T09:30,2026-11-29T09:30,delivered,
"""
DEMO_AS_OF = "2026-11-30T09:00"


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def ts(v):
    return datetime.fromisoformat(str(v).strip())


def analyze(rows, as_of=None, stale_hours=12.0, major_delay_h=24.0, minor_delay_h=4.0):
    now = ts(as_of) if as_of else datetime.now()
    out = []
    for r in rows:
        status = (r.get("status") or "").strip().lower()
        if status == "delivered":
            continue
        pr = int(float(r.get("priority") or 3))
        delay = (ts(r["current_eta"]) - ts(r["planned_eta"])).total_seconds() / 3600
        quiet = (now - ts(r["last_event_time"])).total_seconds() / 3600
        stale = quiet > stale_hours
        held = status == "held"
        if held or (pr == 1 and delay > major_delay_h):
            sev = "CRITICAL"
        elif delay > major_delay_h or (pr == 1 and delay > minor_delay_h) or (pr == 1 and stale):
            sev = "HIGH"
        elif delay > minor_delay_h or stale:
            sev = "MEDIUM"
        else:
            sev = "NONE"
        step = {"CRITICAL": "prepare costed recovery options (reroute, expedite, reschedule) for approval; draft customer notice",
                "HIGH": "contact carrier to confirm cause and new ETA; draft customer notice for review",
                "MEDIUM": "monitor; request tracking update from carrier",
                "NONE": "no action"}[sev]
        reasons = []
        if held:
            reasons.append(f"held: {r.get('hold_reason') or 'reason not given'}")
        if delay > 0:
            reasons.append(f"late by {delay:.1f}h")
        if stale:
            reasons.append(f"no tracking event for {quiet:.1f}h")
        out.append({"shipment_id": r["shipment_id"], "customer": r["customer"], "priority": pr, "value": float(r.get("value") or 0),
                    "delay_hours": round(delay, 1), "hours_since_last_event": round(quiet, 1), "severity": sev,
                    "reasons": reasons, "next_step_draft": step})
    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "NONE": 3}
    out.sort(key=lambda x: (order[x["severity"]], x["priority"], -x["value"]))
    counts = {}
    for o in out:
        counts[o["severity"]] = counts.get(o["severity"], 0) + 1
    return {
        "skill": "shipment-exception-management",
        "label": "FACT: delay and staleness from the tracking data supplied. ESTIMATE: current ETA as reported by the carrier or visibility feed",
        "as_of": str(now),
        "parameters": {"stale_hours": stale_hours, "major_delay_h": major_delay_h, "minor_delay_h": minor_delay_h},
        "severity_counts": counts,
        "value_at_risk_critical_high": round(sum(o["value"] for o in out if o["severity"] in ("CRITICAL", "HIGH")), 2),
        "shipments": out,
        "note": "Draft triage. Expedites above the cost limit need manager approval; customer notices and carrier claims are sent only after a coordinator approves them.",
    }


def to_markdown(res):
    out = ["# Shipment exception triage", f"Label: {res['label']}", f"As of {res['as_of']} | {res['severity_counts']} | Value at risk (critical+high) {res['value_at_risk_critical_high']}", "",
           "| Shipment | Customer | Priority | Delay h | Quiet h | Severity | Reasons | Next step (draft) |", "|---|---|---|---|---|---|---|---|"]
    for s in res["shipments"]:
        out.append(f"| {s['shipment_id']} | {s['customer']} | {s['priority']} | {s['delay_hours']} | {s['hours_since_last_event']} | {s['severity']} | "
                   f"{'; '.join(s['reasons']) or 'none'} | {s['next_step_draft']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--as-of")
    ap.add_argument("--stale-hours", type=float, default=12.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.as_of or (DEMO_AS_OF if a.demo else None), a.stale_hours)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
