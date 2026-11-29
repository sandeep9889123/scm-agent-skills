#!/usr/bin/env python3
"""Requisition-to-PO policy check: delegation of authority, split purchases, off-contract buying.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  req_id, date (YYYY-MM-DD), requester, supplier, category, amount, approver_level (1-4), contract_supplier (yes|no)

Rules (thresholds are parameters; the defaults are an ASSUMPTION, load your own authority matrix):
  required_level  smallest level whose limit >= amount (default limits L1 5,000 | L2 25,000 | L3 100,000 | L4 above)
  under_approved  approver_level < required_level
  split_suspect   same requester + supplier within window_days, each line below a level limit,
                  combined above that limit
  off_contract    contract_supplier = no while the category has a contract supplier in the data

Usage:
  python po_policy_check.py --demo
  python po_policy_check.py --input reqs.csv --limits 5000,25000,100000 --window-days 7 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict
from datetime import date

DEMO_CSV = """req_id,date,requester,supplier,category,amount,approver_level,contract_supplier
R-001,2026-10-01,j.doe,OfficeHub,Office supplies,1200,1,yes
R-002,2026-10-02,a.khan,TechSource,IT hardware,23000,2,yes
R-003,2026-10-03,m.lee,QuickPrint,Marketing print,4800,1,no
R-004,2026-10-05,m.lee,QuickPrint,Marketing print,4900,1,no
R-005,2026-10-07,m.lee,QuickPrint,Marketing print,4700,1,no
R-006,2026-10-08,s.roy,PrintWorks,Marketing print,3000,1,yes
R-007,2026-10-09,a.khan,CloudNine,Software,48000,2,yes
R-008,2026-10-12,j.doe,StaplesPlus,Office supplies,900,1,no
R-009,2026-10-15,p.gupta,Smith Advisory,Consulting,120000,3,yes
R-010,2026-10-20,s.roy,TechSource,IT hardware,8000,2,yes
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


def required_level(amount, limits):
    for i, lim in enumerate(limits):
        if amount <= lim:
            return i + 1
    return len(limits) + 1


def analyze(rows, limits=(5000, 25000, 100000), window_days=7):
    reqs = []
    contract_cats = {r["category"].strip() for r in rows if str(r.get("contract_supplier", "")).strip().lower() == "yes"}
    for r in rows:
        amt = num(r["amount"])
        need = required_level(amt, limits)
        have = int(num(r["approver_level"]))
        off = str(r.get("contract_supplier", "")).strip().lower() != "yes" and r["category"].strip() in contract_cats
        reqs.append({"req_id": r["req_id"], "date": date.fromisoformat(r["date"].strip()), "requester": r["requester"].strip(),
                     "supplier": r["supplier"].strip(), "category": r["category"].strip(), "amount": amt,
                     "required_level": need, "approver_level": have, "flags": []})
        if have < need:
            reqs[-1]["flags"].append(f"under-approved: needs L{need}, approved at L{have}")
        if off:
            reqs[-1]["flags"].append("off-contract: category has a contract supplier")
    groups = defaultdict(list)
    for q in reqs:
        groups[(q["requester"], q["supplier"])].append(q)
    split_sets = []
    for (who, sup), items in groups.items():
        items.sort(key=lambda x: x["date"])
        for i, first in enumerate(items):
            window = [x for x in items[i:] if (x["date"] - first["date"]).days <= window_days]
            total = sum(x["amount"] for x in window)
            for lim in limits:
                if len(window) > 1 and all(x["amount"] <= lim for x in window) and total > lim:
                    ids = [x["req_id"] for x in window]
                    if ids not in [s["req_ids"] for s in split_sets]:
                        split_sets.append({"requester": who, "supplier": sup, "req_ids": ids, "combined": total, "limit_crossed": lim})
                        for x in window:
                            msg = f"possible split purchase with {', '.join(i2 for i2 in ids if i2 != x['req_id'])}"
                            if msg not in x["flags"]:
                                x["flags"].append(msg)
                    break
            else:
                continue
            break
    total = sum(q["amount"] for q in reqs) or 1
    clean = [q for q in reqs if not q["flags"]]
    off_spend = sum(q["amount"] for q in reqs if any(f.startswith("off-contract") for f in q["flags"]))
    for q in reqs:
        q["date"] = str(q["date"])
    return {
        "skill": "requisition-to-po-compliance",
        "label": "FACT: rule results on the supplied requisitions. ASSUMPTION: authority limits unless loaded from policy",
        "parameters": {"limits": list(limits), "window_days": window_days},
        "summary": {"requisitions": len(reqs), "compliant_pct": round(len(clean) / len(reqs) * 100, 1) if reqs else None,
                    "off_contract_spend": off_spend, "off_contract_pct": round(off_spend / total * 100, 1),
                    "split_purchase_sets": len(split_sets),
                    "under_approved": sum(1 for q in reqs if any(f.startswith("under-approved") for f in q["flags"]))},
        "split_sets": split_sets,
        "requisitions": reqs,
        "note": "Draft compliance findings. Holding, cancelling or re-routing a requisition, and any conversation with the requester, is a buyer or policy-owner decision.",
    }


def to_markdown(res):
    s = res["summary"]
    out = ["# Requisition-to-PO compliance", f"Label: {res['label']}", "",
           f"Requisitions {s['requisitions']} | Compliant {s['compliant_pct']}% | Under-approved {s['under_approved']} | "
           f"Split sets {s['split_purchase_sets']} | Off-contract {s['off_contract_pct']}% ({s['off_contract_spend']:.0f})", "",
           "| Req | Date | Requester | Supplier | Amount | Req level | Approved | Flags |", "|---|---|---|---|---|---|---|---|"]
    for q in res["requisitions"]:
        out.append(f"| {q['req_id']} | {q['date']} | {q['requester']} | {q['supplier']} | {q['amount']:.0f} | L{q['required_level']} | L{q['approver_level']} | {'; '.join(q['flags']) or 'none'} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--limits", default="5000,25000,100000")
    ap.add_argument("--window-days", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, tuple(float(x) for x in a.limits.split(",")), a.window_days)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
