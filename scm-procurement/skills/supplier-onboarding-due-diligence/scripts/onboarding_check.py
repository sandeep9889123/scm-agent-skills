#!/usr/bin/env python3
"""Supplier onboarding due-diligence completeness and rule check.

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns:
  supplier, tier (critical|high|standard), tax_id, bank_verified (yes|no), sanctions_screened (yes|no),
  sanctions_hit (yes|no), adverse_media (none|minor|major), questionnaire_pct (0-100),
  certificate_expiry (YYYY-MM-DD or blank), insurance_expiry (YYYY-MM-DD or blank),
  financial_score (1-5, 5 = strong), security_assessment (pass|fail|pending), data_access (yes|no)

The script sorts each supplier into a review status. It never approves a supplier:
  BLOCKED_PENDING_REVIEW  sanctions hit, major adverse media, or failed security where required
  CONDITIONS_NEEDED       gaps that can be closed with conditions or more evidence
  READY_FOR_DECISION      file complete for the human approver (risk committee for critical tier)

Usage:
  python onboarding_check.py --demo
  python onboarding_check.py --input suppliers.csv --as-of 2026-11-30 --json
"""
import argparse
import csv
import io
import json
from datetime import date, timedelta

DEMO_CSV = """supplier,tier,tax_id,bank_verified,sanctions_screened,sanctions_hit,adverse_media,questionnaire_pct,certificate_expiry,insurance_expiry,financial_score,security_assessment,data_access
Alpha Components,critical,TX-1001,yes,yes,no,none,100,2027-06-30,2027-03-31,4,pass,yes
Beta Logistics,high,TX-1002,no,yes,no,minor,85,2026-12-15,2027-01-31,3,pending,no
Gamma Trading,standard,,yes,no,no,none,60,,2027-05-01,2,pending,no
Delta Chemicals,critical,TX-1004,yes,yes,yes,major,100,2027-09-30,2027-09-30,4,pass,no
Epsilon IT Services,high,TX-1005,yes,yes,no,none,100,2027-02-28,2026-12-20,3,fail,yes
"""
DEMO_AS_OF = "2026-11-30"


def load_rows(path=None, text=None):
    handle = open(path, newline="", encoding="utf-8-sig") if path else io.StringIO(text)
    with handle:
        return list(csv.DictReader(handle))


def yes(v):
    return str(v).strip().lower() in ("yes", "y", "true", "1")


def parse_date(v):
    try:
        return date.fromisoformat(str(v).strip())
    except ValueError:
        return None


def analyze(rows, as_of=None, expiry_window_days=30):
    today = parse_date(as_of) if as_of else date.today()
    window = today + timedelta(days=expiry_window_days)
    out = []
    for r in rows:
        tier = (r.get("tier") or "standard").strip().lower()
        blockers, gaps = [], []
        if not (r.get("tax_id") or "").strip():
            gaps.append("tax ID missing")
        if not yes(r.get("sanctions_screened")):
            gaps.append("sanctions screening not done")
        if yes(r.get("sanctions_hit")):
            blockers.append("sanctions screening hit")
        media = (r.get("adverse_media") or "").strip().lower()
        if media == "major":
            blockers.append("major adverse media")
        elif media == "minor":
            gaps.append("minor adverse media needs analyst note")
        if not yes(r.get("bank_verified")):
            gaps.append("bank details not independently verified (no payment set-up)")
        try:
            q = float(r.get("questionnaire_pct") or 0)
        except ValueError:
            q = 0
        if q < 100:
            gaps.append(f"questionnaire {q:.0f}% complete")
        for field, label in (("certificate_expiry", "certificate"), ("insurance_expiry", "insurance")):
            d = parse_date(r.get(field) or "")
            if d is None:
                gaps.append(f"{label} expiry date missing")
            elif d < today:
                gaps.append(f"{label} expired on {d}")
            elif d <= window:
                gaps.append(f"{label} expires {d} (within {expiry_window_days} days)")
        sec = (r.get("security_assessment") or "pending").strip().lower()
        needs_security = tier == "critical" or yes(r.get("data_access"))
        if needs_security and sec == "fail":
            blockers.append("security assessment failed for a supplier that requires it")
        elif needs_security and sec != "pass":
            gaps.append("security assessment pending")
        try:
            fin = float(r.get("financial_score") or 0)
        except ValueError:
            fin = 0
        if tier == "critical" and fin < 3:
            gaps.append("financial score below 3 for critical tier")
        elif fin and fin < 2:
            gaps.append("weak financial score")
        status = "BLOCKED_PENDING_REVIEW" if blockers else ("CONDITIONS_NEEDED" if gaps else "READY_FOR_DECISION")
        approver = "risk committee" if tier == "critical" else "supplier risk analyst and category manager"
        out.append({"supplier": r["supplier"].strip(), "tier": tier, "status": status,
                    "blockers": blockers, "gaps": gaps, "approver": approver})
    counts = {}
    for o in out:
        counts[o["status"]] = counts.get(o["status"], 0) + 1
    return {
        "skill": "supplier-onboarding-due-diligence",
        "label": "FACT: rule results from the supplied file. Evidence quality behind each field is not verified by this script",
        "as_of": str(today),
        "status_counts": counts,
        "suppliers": out,
        "note": "No supplier is approved, rejected or activated by this skill. Vendor master set-up and bank details need a separate, segregated approval.",
    }


def to_markdown(res):
    out = ["# Supplier onboarding check", f"Label: {res['label']}", f"As of {res['as_of']} | {res['status_counts']}", "",
           "| Supplier | Tier | Status | Blockers | Gaps | Approver |", "|---|---|---|---|---|---|"]
    for s in res["suppliers"]:
        out.append(f"| {s['supplier']} | {s['tier']} | {s['status']} | {'; '.join(s['blockers']) or 'none'} | {'; '.join(s['gaps']) or 'none'} | {s['approver']} |")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--as-of")
    ap.add_argument("--expiry-window-days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.as_of or (DEMO_AS_OF if a.demo else None), a.expiry_window_days)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
