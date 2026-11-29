#!/usr/bin/env python3
"""Freight invoice audit: re-rate against contract, flag variances, accessorials, POD and duplicates.

Part of scm-agent-skills (MIT). Standard library only.

Invoices CSV columns:
  invoice_id, carrier, shipment_id, lane, weight_kg, billed_linehaul, billed_fuel, accessorial_code, billed_accessorial, pod (yes|no)
Contracts CSV columns:
  carrier, lane, rate_per_kg, min_charge, fuel_pct, approved_accessorials  (format CODE:amount;CODE:amount)

Expected charges:
  linehaul    = max(min_charge, weight_kg * rate_per_kg)
  fuel        = linehaul * fuel_pct / 100
  accessorial = contract amount if the code is approved, else 0
Status: RATE_NOT_ON_FILE | DUPLICATE | WITHIN_TOLERANCE | VARIANCE
  plus flags: unapproved accessorial, missing proof of delivery
Overcharge = billed_total - expected_total when positive (candidate dispute value, not yet recovered).

Usage:
  python freight_audit.py --demo
  python freight_audit.py --input invoices.csv --contracts contracts.csv --tol-pct 2 --json
"""
import argparse
import csv
import io
import json

DEMO_CONTRACTS = """carrier,lane,rate_per_kg,min_charge,fuel_pct,approved_accessorials
RoadLink,CHI-DAL,0.42,180,18,LIFTGATE:75;DETENTION:100
RoadLink,CHI-ATL,0.47,190,18,LIFTGATE:75
SouthWay,CHI-ATL,0.44,200,17,INSIDE:90
PacificLine,LAX-SEA,0.51,210,19,LIFTGATE:80
"""
DEMO_INVOICES = """invoice_id,carrier,shipment_id,lane,weight_kg,billed_linehaul,billed_fuel,accessorial_code,billed_accessorial,pod
F-1001,RoadLink,S-001,CHI-DAL,400,180.00,32.40,,0,yes
F-1002,RoadLink,S-006,CHI-DAL,350,180.00,32.40,LIFTGATE,95,yes
F-1003,SouthWay,S-003,CHI-ATL,1200,560.00,95.20,RESIDENTIAL,65,yes
F-1004,PacificLine,S-004,LAX-SEA,600,306.00,58.14,,0,no
F-1005,RoadLink,S-001,CHI-DAL,400,180.00,32.40,,0,yes
F-1006,CoastExpress,S-005,LAX-SEA,300,180.00,34.20,,0,yes
F-1007,RoadLink,S-007,CHI-ATL,800,376.00,72.00,,0,yes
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


def parse_acc(text):
    out = {}
    for part in (text or "").split(";"):
        if ":" in part:
            k, v = part.split(":")
            out[k.strip().upper()] = num(v)
    return out


def _next_step(status, flags):
    if "proof of delivery missing" in flags:
        return "hold: request proof of delivery"
    if status == "DUPLICATE":
        return "dispute draft: duplicate billing"
    if status == "RATE_NOT_ON_FILE":
        return "rate request to carrier management"
    if status == "VARIANCE" or any(f.startswith("accessorial") for f in flags):
        return "dispute draft with contract evidence"
    return "eligible for approval"


def analyze(invoices, contracts, tol_pct=2.0):
    book = {(c["carrier"].strip(), c["lane"].strip()): c for c in contracts}
    seen, results = {}, []
    for inv in invoices:
        key = (inv["carrier"].strip(), inv["lane"].strip())
        billed = num(inv["billed_linehaul"]) + num(inv["billed_fuel"]) + num(inv["billed_accessorial"])
        flags = []
        dup_key = (inv["carrier"].strip(), inv["shipment_id"].strip())
        c = book.get(key)
        expected = None
        if dup_key in seen:
            status = "DUPLICATE"
            flags.append(f"shipment already billed on {seen[dup_key]}")
        elif c is None:
            status = "RATE_NOT_ON_FILE"
        else:
            lh = max(num(c["min_charge"]), num(inv["weight_kg"]) * num(c["rate_per_kg"]))
            fuel = lh * num(c["fuel_pct"]) / 100
            code = (inv.get("accessorial_code") or "").strip().upper()
            approved = parse_acc(c.get("approved_accessorials"))
            acc = 0.0
            if code:
                if code in approved:
                    acc = approved[code]
                else:
                    flags.append(f"accessorial {code} not in contract")
            expected = round(lh + fuel + acc, 2)
            var_pct = (billed - expected) / expected * 100 if expected else 0
            status = "WITHIN_TOLERANCE" if abs(var_pct) <= tol_pct else "VARIANCE"
        if str(inv.get("pod", "")).strip().lower() != "yes":
            flags.append("proof of delivery missing")
        seen.setdefault(dup_key, inv["invoice_id"])
        over = billed - expected if expected is not None else (billed if status == "DUPLICATE" else None)
        results.append({"invoice_id": inv["invoice_id"], "carrier": key[0], "lane": key[1], "billed": round(billed, 2),
                         "expected": expected, "variance": None if over is None else round(over, 2), "status": status, "flags": flags,
                         "next_step": _next_step(status, flags)})
    disputes = [r for r in results if r["status"] in ("VARIANCE", "DUPLICATE") and (r["variance"] or 0) > 0]
    clean = [r for r in results if r["status"] == "WITHIN_TOLERANCE" and not r["flags"]]
    return {
        "skill": "freight-invoice-audit",
        "label": "FACT: re-rated from contract table and invoice fields",
        "parameters": {"tolerance_pct": tol_pct},
        "summary": {"invoices": len(results), "first_pass_match_pct": round(len(clean) / len(results) * 100, 1) if results else None,
                    "billed_total": round(sum(r["billed"] for r in results), 2),
                    "candidate_overcharge": round(sum(r["variance"] for r in disputes), 2),
                    "rate_not_on_file": [r["invoice_id"] for r in results if r["status"] == "RATE_NOT_ON_FILE"],
                    "missing_pod": [r["invoice_id"] for r in results if "proof of delivery missing" in r["flags"]]},
        "invoices": results,
        "note": "Draft audit. Approving payment, sending disputes to carriers and variances above tolerance need transportation manager approval. Rating and payment stay segregated.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Freight invoice audit", f"Label: {res['label']}", "",
           f"Invoices {s['invoices']} | First-pass match {s['first_pass_match_pct']}% | Billed {s['billed_total']} | "
           f"Candidate overcharge {s['candidate_overcharge']} | Rate not on file {', '.join(s['rate_not_on_file']) or 'none'} | Missing POD {', '.join(s['missing_pod']) or 'none'}", "",
           "| Invoice | Carrier | Lane | Billed | Expected | Variance | Status | Flags | Next step (draft) |", "|---|---|---|---|---|---|---|---|---|"]
    for r in res["invoices"]:
        out.append(f"| {r['invoice_id']} | {r['carrier']} | {r['lane']} | {r['billed']} | {r['expected']} | {r['variance']} | {r['status']} | "
                   f"{'; '.join(r['flags']) or 'none'} | {r['next_step']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="invoices CSV")
    ap.add_argument("--contracts", help="contracts CSV")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--tol-pct", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.demo:
        inv, con = load_rows(text=DEMO_INVOICES), load_rows(text=DEMO_CONTRACTS)
    elif a.input and a.contracts:
        inv, con = load_rows(a.input), load_rows(a.contracts)
    else:
        ap.error("use --input INVOICES --contracts CONTRACTS, or --demo")
    res = analyze(inv, con, a.tol_pct)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
