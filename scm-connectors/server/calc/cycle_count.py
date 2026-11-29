#!/usr/bin/env python3
"""Cycle count variance analysis, inventory record accuracy (IRA) and count-frequency plan.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns: location, sku, abc_class (A|B|C), system_qty, counted_qty, unit_cost

Rules (tolerances and threshold are parameters; defaults are an ASSUMPTION):
  variance_qty   = counted_qty - system_qty
  within_tol     = |variance_qty| <= system_qty * tolerance[class]  (A 0%, B 2%, C 5%)
  recount        = outside tolerance (blind recount before any adjustment)
  needs_approval = |variance value| > approval_threshold (inventory manager and finance)
  IRA %          = lines within tolerance / lines counted
Count plan: counts per year by class (A 12, B 4, C 2) divided by working days.

Usage:
  python cycle_count.py --demo
  python cycle_count.py --input counts.csv --approval-threshold 500 --json
"""
import argparse
import csv
import io
import json

DEMO_CSV = """location,sku,abc_class,system_qty,counted_qty,unit_cost
A-01-01,SKU-A,A,120,120,85.00
A-01-02,SKU-B,A,60,57,240.00
A-02-01,SKU-C,A,200,200,45.00
B-03-04,SKU-D,B,500,495,12.00
B-03-05,SKU-E,B,300,270,15.00
B-04-01,SKU-F,B,80,80,30.00
C-07-02,SKU-G,C,1000,1030,1.20
C-07-03,SKU-H,C,400,400,2.50
C-08-01,SKU-I,C,250,180,3.00
C-08-02,SKU-J,C,0,24,4.00
"""
DEFAULT_TOL = {"A": 0.0, "B": 0.02, "C": 0.05}
DEFAULT_FREQ = {"A": 12, "B": 4, "C": 2}


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def analyze(rows, tolerance=None, approval_threshold=500.0, frequency=None, working_days=250):
    tol = tolerance or DEFAULT_TOL
    freq = frequency or DEFAULT_FREQ
    lines, class_counts = [], {}
    for r in rows:
        cls = (r.get("abc_class") or "C").strip().upper()
        class_counts[cls] = class_counts.get(cls, 0) + 1
        sys_q, cnt, cost = num(r["system_qty"]), num(r["counted_qty"]), num(r["unit_cost"])
        var = cnt - sys_q
        within = abs(var) <= sys_q * tol.get(cls, 0.05)
        val = var * cost
        lines.append({"location": r["location"], "sku": r["sku"], "class": cls, "system_qty": sys_q, "counted_qty": cnt,
                      "variance_qty": var, "variance_pct": None if not sys_q else round(var / sys_q * 100, 1),
                      "variance_value": round(val, 2), "within_tolerance": within, "recount": not within,
                      "needs_approval": abs(val) > approval_threshold,
                      "note": "unlocated stock or unrecorded receipt: research transactions" if sys_q == 0 and cnt > 0 else ""})
    n = len(lines) or 1
    plan = {c: {"items": k, "counts_per_year": freq.get(c, 2) * k, "counts_per_day": round(freq.get(c, 2) * k / working_days, 2)}
            for c, k in sorted(class_counts.items())}
    return {
        "skill": "cycle-count-variance",
        "label": "FACT: variances from counts supplied. ASSUMPTION: tolerances, approval threshold and count frequencies unless set by policy",
        "parameters": {"tolerance_by_class": tol, "approval_threshold_value": approval_threshold, "frequency_per_year": freq},
        "summary": {"lines": len(lines), "ira_pct": round(sum(l["within_tolerance"] for l in lines) / n * 100, 1),
                    "net_variance_value": round(sum(l["variance_value"] for l in lines), 2),
                    "absolute_variance_value": round(sum(abs(l["variance_value"]) for l in lines), 2),
                    "recounts": sum(l["recount"] for l in lines), "adjustments_needing_approval": sum(l["needs_approval"] for l in lines)},
        "count_plan": plan,
        "lines": lines,
        "note": "Draft. No inventory adjustment is posted by this skill. Counting and adjusting stay segregated; adjustments above threshold need inventory manager and finance approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Cycle count variance", f"Label: {res['label']}", "",
           f"Lines {s['lines']} | IRA {s['ira_pct']}% | Net variance {s['net_variance_value']} | Absolute variance {s['absolute_variance_value']} | "
           f"Recounts {s['recounts']} | Adjustments needing approval {s['adjustments_needing_approval']}", "",
           "| Location | SKU | Class | System | Counted | Var qty | Var % | Var value | Within tol | Recount | Needs approval |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for l in res["lines"]:
        out.append(f"| {l['location']} | {l['sku']} | {l['class']} | {l['system_qty']:.0f} | {l['counted_qty']:.0f} | {l['variance_qty']:+.0f} | "
                   f"{l['variance_pct']} | {l['variance_value']} | {l['within_tolerance']} | {l['recount']} | {l['needs_approval']} |")
    out += ["", "Count plan (ASSUMPTION frequencies):"]
    out += [f"- Class {c}: {p['items']} items, {p['counts_per_year']} counts/year, {p['counts_per_day']} per working day" for c, p in res["count_plan"].items()]
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--approval-threshold", type=float, default=500.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, approval_threshold=a.approval_threshold)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
