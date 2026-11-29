#!/usr/bin/env python3
"""S&OP consensus check: override size, missing reasons, demand vs capacity, FVA.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  family, period, statistical, sales_input, marketing_input, consensus, override_reason, capacity
Optional: actual (closed periods) to compute forecast value added of the consensus step.

Rules:
  override_pct  = (consensus - statistical) / statistical * 100
  undocumented  = |override_pct| > threshold and override_reason empty  (violates assumption log rule)
  capacity_gap  = consensus - capacity (positive = demand exceeds capacity)
  FVA (pts)     = WAPE(statistical) - WAPE(consensus) on rows with actuals

Usage:
  python consensus_gap.py --demo
  python consensus_gap.py --input sop.csv --override-threshold 10 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict

DEMO_CSV = """family,period,statistical,sales_input,marketing_input,consensus,override_reason,capacity,actual
Beverages,2026-07,1000,1150,1200,1120,Retail promo week 28 confirmed,1100,1090
Beverages,2026-08,1050,1300,1100,1250,,1100,
Beverages,2026-09,980,1000,1050,1000,,1100,
Snacks,2026-07,600,560,650,590,,700,640
Snacks,2026-08,620,700,720,760,New listing at regional chain,700,
Snacks,2026-09,640,640,650,640,,700,
Dairy,2026-07,400,380,420,400,,450,410
Dairy,2026-08,410,500,520,500,,450,
Dairy,2026-09,420,430,430,425,,450,
"""


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=None):
    try:
        s = str(value).replace(",", "").strip()
        return float(s) if s != "" else default
    except (TypeError, ValueError):
        return default


def analyze(rows, override_threshold=10.0):
    lines, by_period = [], defaultdict(lambda: {"consensus": 0.0, "capacity": 0.0})
    stat_err = cons_err = act_sum = 0.0
    for r in rows:
        stat = num(r["statistical"], 0.0)
        cons = num(r["consensus"], 0.0)
        cap = num(r.get("capacity"))
        act = num(r.get("actual"))
        ov = (cons - stat) / stat * 100 if stat else None
        reason = (r.get("override_reason") or "").strip()
        flags = []
        if ov is not None and abs(ov) > override_threshold and not reason:
            flags.append("override above threshold with no documented reason")
        gap = None if cap is None else cons - cap
        if gap is not None and gap > 0:
            flags.append("consensus exceeds capacity")
        sales = num(r.get("sales_input"))
        mkt = num(r.get("marketing_input"))
        spread = None
        if sales is not None and mkt is not None and stat:
            spread = round((max(stat, sales, mkt) - min(stat, sales, mkt)) / stat * 100, 1)
        if act is not None:
            stat_err += abs(stat - act)
            cons_err += abs(cons - act)
            act_sum += act
        by_period[r["period"].strip()]["consensus"] += cons
        if cap is not None:
            by_period[r["period"].strip()]["capacity"] += cap
        lines.append({
            "family": r["family"].strip(),
            "period": r["period"].strip(),
            "statistical": stat,
            "consensus": cons,
            "override_pct": None if ov is None else round(ov, 1),
            "input_spread_pct": spread,
            "capacity_gap": gap,
            "reason": reason or None,
            "flags": flags,
        })
    fva = None
    if act_sum:
        fva = round(stat_err / act_sum * 100 - cons_err / act_sum * 100, 2)
    periods = [
        {"period": p, "consensus": v["consensus"], "capacity": v["capacity"], "gap": v["consensus"] - v["capacity"]}
        for p, v in sorted(by_period.items())
    ]
    flagged = [l for l in lines if l["flags"]]
    return {
        "skill": "sop-consensus-planning",
        "label": "FACT: computed from the plan rows",
        "parameters": {"override_threshold_pct": override_threshold},
        "summary": {
            "rows": len(lines),
            "rows_flagged": len(flagged),
            "undocumented_overrides": sum(1 for l in lines if any("no documented reason" in f for f in l["flags"])),
            "periods_over_capacity": [p["period"] for p in periods if p["gap"] > 0],
            "consensus_fva_points": fva,
        },
        "periods": periods,
        "lines": lines,
        "note": "Draft for the demand review. Publishing the consensus plan requires approval in the demand review meeting.",
    }


def to_markdown(res):
    s = res["summary"]
    out = [
        "# S&OP consensus check",
        f"Label: {res['label']}",
        "",
        f"Rows {s['rows']} | Flagged {s['rows_flagged']} | Undocumented overrides {s['undocumented_overrides']} | "
        f"Periods over capacity {', '.join(s['periods_over_capacity']) or 'none'} | Consensus FVA {s['consensus_fva_points']} pts",
        "",
        "| Family | Period | Stat | Consensus | Override % | Input spread % | Capacity gap | Flags |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for l in res["lines"]:
        out.append(
            f"| {l['family']} | {l['period']} | {l['statistical']} | {l['consensus']} | {l['override_pct']} | "
            f"{l['input_spread_pct']} | {l['capacity_gap']} | {'; '.join(l['flags']) or 'none'} |"
        )
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--override-threshold", type=float, default=10.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.override_threshold)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
