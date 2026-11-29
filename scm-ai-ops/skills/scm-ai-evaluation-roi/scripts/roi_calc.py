#!/usr/bin/env python3
"""AI workflow ROI: labor and error savings, run cost, payback, 3-year NPV, cost per successful task.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns (one row per scenario, for example low, base, high):
  scenario, annual_cases, minutes_baseline, minutes_with_ai, loaded_cost_per_hour, success_rate,
  error_rate_baseline, error_rate_with_ai, cost_per_error, build_cost, run_cost_per_case, annual_platform_cost
Every input is an ESTIMATE or ASSUMPTION until it is measured in a pilot. success_rate is the share of
cases the AI workflow completes correctly (from evaluation, not from a vendor claim).

Formulas:
  labor_saving   = annual_cases * success_rate * (minutes_baseline - minutes_with_ai) / 60 * loaded_cost_per_hour
  error_saving   = annual_cases * (error_rate_baseline - error_rate_with_ai) * cost_per_error
  run_cost       = annual_cases * run_cost_per_case + annual_platform_cost
  net_annual     = labor_saving + error_saving - run_cost
  payback_months = build_cost / (net_annual / 12)   (None if net_annual <= 0)
  npv_3y         = -build_cost + sum(net_annual / (1 + rate)^t, t = 1..3)
  cost_per_successful_task = (run_cost + build_cost / 3) / (annual_cases * success_rate)
Labor saving is capacity released; it becomes cash only if the business redeploys or avoids hiring.

Usage:
  python roi_calc.py --demo
  python roi_calc.py --input scenarios.csv --discount-rate 0.12 --json
"""
import argparse
import csv
import io
import json

DEMO_CSV = """scenario,annual_cases,minutes_baseline,minutes_with_ai,loaded_cost_per_hour,success_rate,error_rate_baseline,error_rate_with_ai,cost_per_error,build_cost,run_cost_per_case,annual_platform_cost
low,40000,12,6,32,0.60,0.040,0.030,45,180000,0.35,30000
base,60000,12,4,32,0.75,0.040,0.020,45,180000,0.30,30000
high,80000,12,3,32,0.85,0.040,0.012,45,180000,0.25,30000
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


def analyze(rows, discount_rate=0.10):
    out = []
    for r in rows:
        n, sr = num(r["annual_cases"]), num(r["success_rate"])
        labor = n * sr * (num(r["minutes_baseline"]) - num(r["minutes_with_ai"])) / 60 * num(r["loaded_cost_per_hour"])
        errors = n * (num(r["error_rate_baseline"]) - num(r["error_rate_with_ai"])) * num(r["cost_per_error"])
        run = n * num(r["run_cost_per_case"]) + num(r["annual_platform_cost"])
        net = labor + errors - run
        build = num(r["build_cost"])
        payback = build / (net / 12) if net > 0 else None
        npv = -build + sum(net / (1 + discount_rate) ** t for t in (1, 2, 3))
        cpst = (run + build / 3) / (n * sr) if n * sr else None
        out.append({"scenario": r["scenario"], "labor_saving": round(labor), "error_saving": round(errors), "run_cost": round(run),
                    "net_annual_benefit": round(net), "payback_months": None if payback is None else round(payback, 1),
                    "npv_3y": round(npv), "cost_per_successful_task": None if cpst is None else round(cpst, 2)})
    return {
        "skill": "scm-ai-evaluation-roi",
        "label": "ESTIMATE: every input until measured in a pilot. FACT: arithmetic. ASSUMPTION: discount rate and that released capacity is redeployed",
        "parameters": {"discount_rate": discount_rate, "horizon_years": 3},
        "scenarios": out,
        "break_even_note": "If the low scenario NPV is negative, state the success rate or volume needed to break even before anyone commits budget.",
        "note": "Draft business case input. Budget commitment and go-live decisions belong to the sponsor and governance board.",
    }


def to_markdown(res):
    out = ["# AI workflow ROI", f"Label: {res['label']}", "",
           "| Scenario | Labor saving | Error saving | Run cost | Net annual | Payback months | NPV 3y | Cost per successful task |", "|---|---|---|---|---|---|---|---|"]
    for s in res["scenarios"]:
        out.append(f"| {s['scenario']} | {s['labor_saving']} | {s['error_saving']} | {s['run_cost']} | {s['net_annual_benefit']} | {s['payback_months']} | {s['npv_3y']} | {s['cost_per_successful_task']} |")
    out += ["", res["break_even_note"], "", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--discount-rate", type=float, default=0.10)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.discount_rate)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
