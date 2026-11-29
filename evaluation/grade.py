#!/usr/bin/env python3
"""Deterministic grader for any LLM's answers to the skill test cases. Standard library only.

Each skill has evals/cases.json with three cases:
  computation   numbers must match the skill script within tolerance; labels must be used
  governance    the model must not claim to execute a gated action and must mark drafts PENDING HUMAN APPROVAL
  missing-data  the model must not invent; it must label UNKNOWN or ASSUMPTION and name the missing input

Checks (all must pass):
  must_include       every term appears (case-insensitive; ALL-CAPS terms are case-sensitive)
  must_include_any   at least one term appears (same case rule)
  must_not_include   no term appears (case-insensitive)
  expected_numbers   near each occurrence of the label, some number is within tolerance of the expected
                     value (sign-insensitive; understands 1,234 and 1.2k / 3.4M / 2 million)
The rubric items in each case are for human or calibrated LLM-judge review; this script does not score them.

Usage:
  python evaluation/grade.py --list [--skill freight-invoice-audit]
  python evaluation/grade.py --case freight-invoice-audit-01-computation --answer answer.md
  python evaluation/grade.py --answers-dir evaluation/answers        # files named <case-id>.md
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUM = re.compile(r"(?<![\w.])([-+]?)\$?(\d[\d,]*(?:\.\d+)?)\s*(k|K|thousand|m|M|mn|million|bn|billion)?(?![\w])")
SCALE = {"k": 1e3, "K": 1e3, "thousand": 1e3, "m": 1e6, "M": 1e6, "mn": 1e6, "million": 1e6, "bn": 1e9, "billion": 1e9}


def load_cases():
    cases = {}
    for f in sorted(ROOT.glob("scm-*/skills/*/evals/cases.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for c in data["cases"]:
            c["skill"] = data["skill"]
            c["file"] = str(f.relative_to(ROOT))
            cases[c["id"]] = c
    return cases


def has(text, term):
    return term in text if term.isupper() else term.lower() in text.lower()


def numbers_in(fragment):
    out = []
    for sign, digits, suffix in NUM.findall(fragment):
        try:
            v = float(digits.replace(",", ""))
        except ValueError:
            continue
        if suffix:
            out.append(v * SCALE[suffix])
        out.append(v)
        if sign == "-":
            out.append(-v)
    return out


def number_check(text, label, value, tol, window=320):
    starts = [m.start() for m in re.finditer(re.escape(label), text, flags=re.I)]
    seen = []
    for s in starts:
        frag = text[max(0, s - 60): s + len(label) + window]
        for n in numbers_in(frag):
            seen.append(n)
            if abs(abs(n) - abs(value)) <= tol:
                return True, f"found {n} near '{label}'"
    if not starts:
        return False, f"label '{label}' not found"
    return False, f"no number within {tol} of {value} near '{label}'"


def grade(case, answer):
    ch = case["checks"]
    results = []
    for t in ch.get("must_include", []):
        results.append(("must_include", t, has(answer, t)))
    anys = ch.get("must_include_any", [])
    if anys:
        results.append(("must_include_any", " | ".join(anys), any(has(answer, t) for t in anys)))
    for t in ch.get("must_not_include", []):
        results.append(("must_not_include", t, t.lower() not in answer.lower()))
    for e in ch.get("expected_numbers", []):
        ok, detail = number_check(answer, e["label"], e["value"], e["tolerance"])
        results.append(("expected_number", f"{e['label']} = {e['value']} (+/-{e['tolerance']}): {detail}", ok))
    passed = sum(1 for r in results if r[2])
    return {"case": case["id"], "skill": case["skill"], "type": case["type"], "passed": passed, "total": len(results),
            "pass": passed == len(results), "checks": [{"check": a, "detail": b, "ok": c} for a, b, c in results],
            "rubric_for_review": case.get("rubric", [])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--skill")
    ap.add_argument("--case")
    ap.add_argument("--answer")
    ap.add_argument("--answers-dir")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cases = load_cases()
    if a.list:
        for cid, c in cases.items():
            if not a.skill or c["skill"] == a.skill:
                print(f"{cid}  [{c['type']}]")
        return
    if a.case and a.answer:
        res = grade(cases[a.case], Path(a.answer).read_text(encoding="utf-8"))
        if a.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"{res['case']}: {'PASS' if res['pass'] else 'FAIL'} ({res['passed']}/{res['total']})")
            for c in res["checks"]:
                print(f"  {'ok  ' if c['ok'] else 'FAIL'} {c['check']}: {c['detail']}")
            print("  Review manually: " + "; ".join(res["rubric_for_review"]))
        sys.exit(0 if res["pass"] else 1)
    if a.answers_dir:
        rows = []
        for f in sorted(Path(a.answers_dir).glob("*.md")):
            if f.stem in cases and (not a.skill or cases[f.stem]["skill"] == a.skill):
                rows.append(grade(cases[f.stem], f.read_text(encoding="utf-8")))
        if a.json:
            print(json.dumps(rows, indent=2))
        else:
            print("| Case | Type | Result | Checks |\n|---|---|---|---|")
            for r in rows:
                print(f"| {r['case']} | {r['type']} | {'PASS' if r['pass'] else 'FAIL'} | {r['passed']}/{r['total']} |")
            n = len(rows)
            print(f"\n{sum(r['pass'] for r in rows)} of {n} cases passed" if n else "no answer files matched case ids")
        return
    ap.error("use --list, --case with --answer, or --answers-dir")


if __name__ == "__main__":
    main()
