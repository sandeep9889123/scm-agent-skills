#!/usr/bin/env python3
"""Commodity index tracker: month-on-month, 3-month and year-on-year change, volatility, cost impact.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns: commodity, month (YYYY-MM), index
  Use a published index you can cite (exchange settlement, government statistics, or a licensed
  price reporting agency). The script does not fetch prices.
Parameter --cost-share commodity=share,... gives the share of your product or category cost that the
  commodity represents (an ASSUMPTION unless taken from a cost breakdown).

Outputs per commodity:
  mom_pct, three_month_pct, yoy_pct (needs 13 months), volatility_pct (stdev of monthly % changes)
  cost_impact_pct = cost_share * three_month_pct  (ESTIMATE: assumes full pass-through, no hedges, no contract lag)

Usage:
  python commodity_tracker.py --demo
  python commodity_tracker.py --input index.csv --cost-share steel=0.35,resin=0.20 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict
from statistics import pstdev

DEMO_CSV = """commodity,month,index
steel,2025-10,100.0
steel,2025-11,101.5
steel,2025-12,99.8
steel,2026-01,102.4
steel,2026-02,104.0
steel,2026-03,106.2
steel,2026-04,105.1
steel,2026-05,107.9
steel,2026-06,110.3
steel,2026-07,112.0
steel,2026-08,111.4
steel,2026-09,114.8
steel,2026-10,118.1
resin,2026-05,100.0
resin,2026-06,97.5
resin,2026-07,95.2
resin,2026-08,96.0
resin,2026-09,92.4
resin,2026-10,90.1
diesel,2026-05,100.0
diesel,2026-06,104.0
diesel,2026-07,99.0
diesel,2026-08,107.5
diesel,2026-09,101.0
diesel,2026-10,109.0
"""
DEMO_SHARES = "steel=0.35,resin=0.20,diesel=0.06"


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def pct(a, b):
    return (b - a) / a * 100 if a else None


def analyze(rows, cost_share=None):
    shares = {}
    for part in (cost_share or "").split(","):
        if "=" in part:
            k, v = part.split("=")
            shares[k.strip()] = float(v)
    series = defaultdict(list)
    for r in rows:
        series[r["commodity"].strip()].append((r["month"].strip(), float(r["index"])))
    out = []
    for c in sorted(series):
        s = sorted(series[c])
        vals = [v for _, v in s]
        changes = [pct(vals[i - 1], vals[i]) for i in range(1, len(vals))]
        mom = changes[-1] if changes else None
        m3 = pct(vals[-4], vals[-1]) if len(vals) >= 4 else None
        yoy = pct(vals[-13], vals[-1]) if len(vals) >= 13 else None
        vol = pstdev(changes) if len(changes) > 1 else None
        share = shares.get(c)
        impact = share * m3 if (share is not None and m3 is not None) else None
        direction = None if m3 is None else ("rising" if m3 > 2 else ("falling" if m3 < -2 else "flat"))
        out.append({"commodity": c, "latest_month": s[-1][0], "latest_index": vals[-1], "months": len(vals),
                    "mom_pct": None if mom is None else round(mom, 2), "three_month_pct": None if m3 is None else round(m3, 2),
                    "yoy_pct": None if yoy is None else round(yoy, 2), "volatility_pct": None if vol is None else round(vol, 2),
                    "trend_3m": direction, "cost_share": share,
                    "cost_impact_pct_estimate": None if impact is None else round(impact, 2)})
    return {
        "skill": "market-intelligence-brief",
        "label": "FACT: changes computed from the index series supplied (cite its source). ESTIMATE: cost impact. ASSUMPTION: cost shares and full pass-through",
        "commodities": out,
        "total_cost_impact_pct_estimate": round(sum(o["cost_impact_pct_estimate"] or 0 for o in out), 2),
        "note": "Draft market input. Hedging, contract re-openers, price-change acceptance and supplier negotiations are category manager decisions.",
    }


def to_markdown(res):
    out = ["# Commodity tracker", f"Label: {res['label']}", "",
           "| Commodity | Latest | Index | MoM % | 3M % | YoY % | Volatility % | Trend | Cost share | Cost impact % (ESTIMATE) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for o in res["commodities"]:
        out.append(f"| {o['commodity']} | {o['latest_month']} | {o['latest_index']} | {o['mom_pct']} | {o['three_month_pct']} | {o['yoy_pct']} | "
                   f"{o['volatility_pct']} | {o['trend_3m']} | {o['cost_share']} | {o['cost_impact_pct_estimate']} |")
    out += ["", f"Combined cost impact ESTIMATE: {res['total_cost_impact_pct_estimate']}%", "", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--cost-share")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.cost_share or (DEMO_SHARES if a.demo else None))
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
