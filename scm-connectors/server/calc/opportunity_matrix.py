#!/usr/bin/env python3
"""AI opportunity matrix: place candidate SCM AI use cases by value and readiness, with governance gates.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  use_case, workflow, pattern (P01-P18 or free text), annual_value_estimate, data_readiness (1-5),
  feasibility (1-5), risk (1-5, 5 = highest risk), autonomy (A0|A1|A2|A3)
annual_value_estimate is the user's ESTIMATE; the script never invents value.

Placement (a sorting aid, not a decision):
  value tier   = top third of value estimates -> high, else low
  readiness    = mean(data_readiness, feasibility); >= 3.5 -> ready
  quadrant     = high+ready "Pilot-ready", high+not ready "Data or process work first",
                 low+ready "Quick win", low+not ready "Park"
  governance gate = risk >= 4 or autonomy A3 -> needs governance review before any pilot
                    autonomy A2 -> per-action human approval must be designed in

Usage:
  python opportunity_matrix.py --demo
  python opportunity_matrix.py --input use_cases.csv --json
"""
import argparse
import csv
import io
import json

DEMO_CSV = """use_case,workflow,pattern,annual_value_estimate,data_readiness,feasibility,risk,autonomy
Statistical baseline and driver explanations,WF-0033 Consensus demand planning,P04,900000,4,4,2,A0
Freight invoice extraction and re-rating,WF-0042 Freight invoice audit,P01,350000,4,4,2,A2
Dispute drafting agent for carrier invoices,WF-0042 Freight invoice audit,P07,220000,3,3,3,A2
Shipment delay prediction,WF-0043 Shipment exceptions,P04,600000,2,3,2,A0
Carrier outreach agent,WF-0043 Shipment exceptions,P06,180000,3,2,4,A3
Bid normalization and evaluation draft,WF-0097 Sourcing events,P14,400000,3,4,2,A1
Supplier evidence extraction,WF-0098 Supplier onboarding,P01,250000,2,3,3,A2
Invoice exception case worker,WF-0091 Supplier invoice matching,P07,700000,4,3,3,A2
Vision cycle counts,WF-0045 Cycle counting,P13,150000,2,2,2,A2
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


def analyze(rows, ready_cutoff=3.5):
    vals = sorted((num(r["annual_value_estimate"]) for r in rows), reverse=True)
    k = max(1, round(len(vals) / 3))
    high_cut = vals[k - 1] if vals else 0
    out = []
    for r in rows:
        v = num(r["annual_value_estimate"])
        readiness = (num(r["data_readiness"]) + num(r["feasibility"])) / 2
        high, ready = v >= high_cut, readiness >= ready_cutoff
        quad = ("Pilot-ready" if ready else "Data or process work first") if high else ("Quick win" if ready else "Park")
        risk, auto = num(r["risk"]), (r.get("autonomy") or "A0").strip().upper()
        gates = []
        if risk >= 4 or auto == "A3":
            gates.append("governance review before any pilot")
        if auto in ("A2", "A3"):
            gates.append("design per-action human approval and full trace")
        out.append({"use_case": r["use_case"], "workflow": r["workflow"], "pattern": r.get("pattern", ""), "value_estimate": v,
                    "readiness": round(readiness, 1), "risk": risk, "autonomy": auto, "quadrant": quad, "gates": gates})
    order = {"Pilot-ready": 0, "Quick win": 1, "Data or process work first": 2, "Park": 3}
    out.sort(key=lambda x: (order[x["quadrant"]], -x["value_estimate"]))
    return {
        "skill": "scm-ai-opportunity-scan",
        "label": "ESTIMATE: value figures supplied by the user. ASSUMPTION: readiness and risk ratings. FACT: placement arithmetic",
        "parameters": {"high_value_cutoff": high_cut, "ready_cutoff": ready_cutoff},
        "quadrant_counts": {q: sum(1 for o in out if o["quadrant"] == q) for q in order},
        "use_cases": out,
        "note": "Placement is a sorting aid. Which use case to pilot, and with what budget, is the business owner's decision.",
    }


def to_markdown(res):
    out = ["# AI opportunity matrix", f"Label: {res['label']}", f"Quadrants {res['quadrant_counts']}", "",
           "| Use case | Workflow | Pattern | Value ESTIMATE | Readiness | Risk | Autonomy | Quadrant | Gates |", "|---|---|---|---|---|---|---|---|---|"]
    for o in res["use_cases"]:
        out.append(f"| {o['use_case']} | {o['workflow']} | {o['pattern']} | {o['value_estimate']:.0f} | {o['readiness']} | {o['risk']:.0f} | "
                   f"{o['autonomy']} | {o['quadrant']} | {'; '.join(o['gates']) or 'none'} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--ready-cutoff", type=float, default=3.5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.ready_cutoff)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
