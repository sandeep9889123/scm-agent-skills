#!/usr/bin/env python3
"""Carrier selection by lane: cheapest carrier that meets transit and on-time constraints.

Part of scm-agent-skills (MIT). Standard library only.

Rates CSV columns:     lane, carrier, mode, rate_per_kg, min_charge, transit_days, on_time_pct
Shipments CSV columns: shipment_id, lane, weight_kg, max_transit_days

For each shipment:
  cost(carrier) = max(min_charge, weight_kg * rate_per_kg)
  eligible      = transit_days <= max_transit_days and on_time_pct >= min_on_time
  pick          = lowest cost eligible carrier; runner-up shown for negotiation context
  NO_ELIGIBLE   when no carrier meets the constraints (needs a planner decision)
On-time percentages are only as good as the carrier scorecard behind them (label them FACT only if
they come from your own delivery data, otherwise ASSUMPTION).

Usage:
  python carrier_selection.py --demo
  python carrier_selection.py --input shipments.csv --rates rates.csv --min-on-time 92 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict

DEMO_RATES = """lane,carrier,mode,rate_per_kg,min_charge,transit_days,on_time_pct
CHI-DAL,RoadLink,LTL,0.42,180,3,93
CHI-DAL,FastFreight,LTL,0.38,220,4,88
CHI-DAL,TruckOne,FTL,0.21,1450,2,96
CHI-ATL,RoadLink,LTL,0.47,190,3,91
CHI-ATL,SouthWay,LTL,0.44,200,3,94
LAX-SEA,PacificLine,LTL,0.51,210,3,90
LAX-SEA,CoastExpress,LTL,0.58,180,2,97
"""
DEMO_SHIPMENTS = """shipment_id,lane,weight_kg,max_transit_days
S-001,CHI-DAL,400,4
S-002,CHI-DAL,9000,3
S-003,CHI-ATL,1200,3
S-004,LAX-SEA,600,2
S-005,LAX-SEA,300,1
S-006,CHI-DAL,350,3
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


def analyze(shipments, rates, min_on_time=90.0):
    by_lane = defaultdict(list)
    for r in rates:
        by_lane[r["lane"].strip()].append(r)
    results, lane_cost = [], defaultdict(float)
    for s in shipments:
        lane, w, max_t = s["lane"].strip(), num(s["weight_kg"]), num(s["max_transit_days"])
        options = []
        for r in by_lane.get(lane, []):
            cost = max(num(r["min_charge"]), w * num(r["rate_per_kg"]))
            eligible = num(r["transit_days"]) <= max_t and num(r["on_time_pct"]) >= min_on_time
            options.append({"carrier": r["carrier"].strip(), "mode": r["mode"].strip(), "cost": round(cost, 2),
                            "transit_days": num(r["transit_days"]), "on_time_pct": num(r["on_time_pct"]), "eligible": eligible})
        eligible = sorted([o for o in options if o["eligible"]], key=lambda o: o["cost"])
        cheapest_any = min(options, key=lambda o: o["cost"]) if options else None
        if eligible:
            pick, runner = eligible[0], (eligible[1] if len(eligible) > 1 else None)
            status = "SELECTED_DRAFT"
            lane_cost[lane] += pick["cost"]
        else:
            pick, runner, status = None, None, "NO_ELIGIBLE"
        service_premium = None
        if pick and cheapest_any and cheapest_any["cost"] < pick["cost"]:
            service_premium = round(pick["cost"] - cheapest_any["cost"], 2)
        results.append({"shipment_id": s["shipment_id"], "lane": lane, "weight_kg": w, "status": status,
                        "carrier": pick["carrier"] if pick else None, "mode": pick["mode"] if pick else None,
                        "cost": pick["cost"] if pick else None,
                        "runner_up": runner["carrier"] if runner else None,
                        "runner_up_cost": runner["cost"] if runner else None,
                        "service_premium_vs_cheapest_any": service_premium,
                        "options_considered": len(options)})
    return {
        "skill": "carrier-selection-planning",
        "label": "FACT: costs from the rate table. ASSUMPTION: on-time % unless measured from your own deliveries",
        "parameters": {"min_on_time_pct": min_on_time},
        "summary": {"shipments": len(results), "selected": sum(1 for r in results if r["status"] == "SELECTED_DRAFT"),
                    "no_eligible": [r["shipment_id"] for r in results if r["status"] == "NO_ELIGIBLE"],
                    "planned_cost": round(sum(r["cost"] or 0 for r in results), 2),
                    "service_premium_paid": round(sum(r["service_premium_vs_cheapest_any"] or 0 for r in results), 2),
                    "cost_by_lane": {k: round(v, 2) for k, v in lane_cost.items()}},
        "shipments": results,
        "note": "Draft carrier plan. Tendering loads, booking capacity or changing routing guides requires transportation planner approval.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Carrier selection plan", f"Label: {res['label']}", "",
           f"Shipments {s['shipments']} | Selected {s['selected']} | No eligible carrier {', '.join(s['no_eligible']) or 'none'} | "
           f"Planned cost {s['planned_cost']} | Service premium {s['service_premium_paid']}", "",
           "| Shipment | Lane | kg | Status | Carrier | Mode | Cost | Runner-up | Runner-up cost | Premium vs cheapest |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["shipments"]:
        out.append(f"| {r['shipment_id']} | {r['lane']} | {r['weight_kg']:.0f} | {r['status']} | {r['carrier']} | {r['mode']} | {r['cost']} | "
                   f"{r['runner_up']} | {r['runner_up_cost']} | {r['service_premium_vs_cheapest_any']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="shipments CSV")
    ap.add_argument("--rates", help="rates CSV")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--min-on-time", type=float, default=90.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.demo:
        shipments, rates = load_rows(text=DEMO_SHIPMENTS), load_rows(text=DEMO_RATES)
    elif a.input and a.rates:
        shipments, rates = load_rows(a.input), load_rows(a.rates)
    else:
        ap.error("use --input SHIPMENTS --rates RATES, or --demo")
    res = analyze(shipments, rates, a.min_on_time)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
