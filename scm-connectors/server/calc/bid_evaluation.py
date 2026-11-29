#!/usr/bin/env python3
"""Weighted bid evaluation with price normalization and weight-sensitivity check.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns: supplier, price, plus one 0-100 column per non-price criterion
  (for example quality, delivery, risk, sustainability). For risk, 100 = lowest risk.

Method:
  price_score = lowest_price / price * 100
  total       = sum(weight_i * score_i) / sum(weights)
  sensitivity = shift each weight by +/-10 points (renormalized) and record whether the leader changes
Weights must be fixed before bids are opened (sealed-bid control). The script records the
weights it used so the evaluation file is auditable.

Usage:
  python bid_evaluation.py --demo
  python bid_evaluation.py --input bids.csv --weights price=40,quality=30,delivery=20,risk=10 --budget 250000
"""
import argparse
import csv
import io
import json

DEMO_CSV = """supplier,price,quality,delivery,risk,sustainability
Supplier A,248000,82,88,75,60
Supplier B,231000,74,80,70,55
Supplier C,262000,91,85,88,80
Supplier D,219000,65,70,60,40
"""
DEFAULT_WEIGHTS = "price=40,quality=25,delivery=20,risk=15"


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def num(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def parse_weights(text):
    weights = {}
    for part in text.split(","):
        k, v = part.split("=")
        weights[k.strip()] = float(v)
    return weights


def score(rows, weights):
    prices = [num(r["price"]) for r in rows if num(r["price"]) > 0]
    low = min(prices) if prices else 0
    wsum = sum(weights.values())
    results = []
    for r in rows:
        p = num(r["price"])
        parts = {}
        for crit in weights:
            parts[crit] = (low / p * 100) if crit == "price" and p else num(r.get(crit))
        total = sum(weights[c] * parts[c] for c in weights) / wsum
        results.append({"supplier": r["supplier"].strip(), "price": p,
                        "scores": {k: round(v, 1) for k, v in parts.items()}, "total": round(total, 2)})
    results.sort(key=lambda x: -x["total"])
    return results


def analyze(rows, weights_text=DEFAULT_WEIGHTS, budget=None):
    weights = parse_weights(weights_text)
    ranked = score(rows, weights)
    leader = ranked[0]["supplier"] if ranked else None
    sensitivity = []
    for crit in weights:
        for delta in (-10, 10):
            w2 = dict(weights)
            w2[crit] = max(0.0, w2[crit] + delta)
            new_leader = score(rows, w2)[0]["supplier"]
            sensitivity.append({"criterion": crit, "delta_points": delta, "leader": new_leader, "changes": new_leader != leader})
    for i, r in enumerate(ranked):
        r["rank"] = i + 1
        r["over_budget"] = bool(budget) and r["price"] > budget
    margin = round(ranked[0]["total"] - ranked[1]["total"], 2) if len(ranked) > 1 else None
    flips = [s for s in sensitivity if s["changes"]]
    return {
        "skill": "sourcing-event-evaluation",
        "label": "FACT: scores computed from submitted bids and fixed weights. Non-price scores are evaluator judgments recorded as inputs",
        "weights": weights,
        "budget": budget,
        "ranking": ranked,
        "leader": leader,
        "lead_margin_points": margin,
        "leader_stable_under_plus_minus_10": not flips,
        "sensitivity_flips": flips,
        "participation": {"bidders": len(ranked), "below_minimum_3": len(ranked) < 3},
        "note": "Draft evaluation. The award recommendation is approved per the authority matrix; no award or rejection is communicated to suppliers by this skill.",
    }


def to_markdown(res):
    out = ["# Bid evaluation", f"Label: {res['label']}", "",
           f"Weights {res['weights']} | Leader {res['leader']} by {res['lead_margin_points']} pts | "
           f"Stable under +/-10 weight shifts: {res['leader_stable_under_plus_minus_10']}", "",
           "| Rank | Supplier | Price | Scores | Weighted total | Over budget |", "|---|---|---|---|---|---|"]
    for r in res["ranking"]:
        out.append(f"| {r['rank']} | {r['supplier']} | {r['price']:.0f} | {r['scores']} | {r['total']} | {r['over_budget']} |")
    if res["sensitivity_flips"]:
        out += ["", "Weight shifts that change the leader:"]
        out += [f"- {s['criterion']} {s['delta_points']:+d} pts -> {s['leader']}" for s in res["sensitivity_flips"]]
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--weights", default=DEFAULT_WEIGHTS)
    ap.add_argument("--budget", type=float)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    budget = a.budget if (a.budget or not a.demo) else 250000
    res = analyze(rows, a.weights, budget)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
