#!/usr/bin/env python3
"""Should-cost build-up and total cost of ownership (TCO) comparison.

Part of scm-agent-skills (MIT). Standard library only.

Mode should-cost: CSV columns component, kind, qty, unit_rate
  kind is one of material, labor, machine, freight, other
  direct     = sum(qty * unit_rate)
  overhead   = (labor + machine) * overhead_pct
  sga        = (direct + overhead) * sga_pct
  margin     = (direct + overhead + sga) * margin_pct
  should_cost = direct + overhead + sga + margin; gap = quoted_price - should_cost
  Percentages are ASSUMPTIONS unless sourced from the supplier's cost breakdown.

Mode tco: CSV columns option, unit_price, annual_volume, freight_per_unit, duty_pct,
  lead_time_days, holding_rate, defect_rate, cost_per_defect
  tco_unit = price + freight + price*duty + price*holding_rate*lead_time/365 + defect_rate*cost_per_defect

Usage:
  python should_cost.py --demo
  python should_cost.py --mode should-cost --input bom.csv --quoted-price 42.5 --overhead-pct 0.35
  python should_cost.py --mode tco --input options.csv --json
"""
import argparse
import csv
import io
import json

DEMO_SHOULD_COST = """component,kind,qty,unit_rate
Aluminum 6061 billet (kg),material,1.8,3.10
Fasteners kit,material,1,0.85
CNC machining (hours),machine,0.35,48.00
Assembly labor (hours),labor,0.25,22.00
Anodizing,other,1,1.40
Packaging,material,1,0.60
Inbound freight per unit,freight,1,0.75
"""

DEMO_TCO = """option,unit_price,annual_volume,freight_per_unit,duty_pct,lead_time_days,holding_rate,defect_rate,cost_per_defect
Domestic supplier,34.00,20000,0.60,0,14,0.22,0.004,120
Nearshore supplier,30.50,20000,1.40,0.025,30,0.22,0.008,120
Offshore supplier,26.80,20000,2.60,0.065,65,0.22,0.030,120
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


def should_cost(rows, overhead_pct=0.30, sga_pct=0.08, margin_pct=0.10, quoted_price=None):
    by_kind, comps = {}, []
    for r in rows:
        ext = num(r["qty"]) * num(r["unit_rate"])
        kind = (r.get("kind") or "other").strip().lower()
        by_kind[kind] = by_kind.get(kind, 0.0) + ext
        comps.append({"component": r["component"], "kind": kind, "extended": round(ext, 4)})
    direct = sum(by_kind.values())
    overhead = (by_kind.get("labor", 0) + by_kind.get("machine", 0)) * overhead_pct
    sga = (direct + overhead) * sga_pct
    margin = (direct + overhead + sga) * margin_pct
    total = direct + overhead + sga + margin
    res = {
        "mode": "should-cost",
        "assumptions": {"overhead_pct_on_conversion": overhead_pct, "sga_pct": sga_pct, "margin_pct": margin_pct},
        "components": comps,
        "by_kind": {k: round(v, 4) for k, v in by_kind.items()},
        "direct_cost": round(direct, 2),
        "overhead": round(overhead, 2),
        "sga": round(sga, 2),
        "margin": round(margin, 2),
        "should_cost": round(total, 2),
    }
    if quoted_price:
        res["quoted_price"] = quoted_price
        res["gap"] = round(quoted_price - total, 2)
        res["gap_pct_of_quote"] = round((quoted_price - total) / quoted_price * 100, 1)
    return res


def tco(rows):
    opts = []
    for r in rows:
        p = num(r["unit_price"])
        vol = num(r["annual_volume"])
        freight = num(r["freight_per_unit"])
        duty = p * num(r["duty_pct"])
        carry = p * num(r["holding_rate"]) * num(r["lead_time_days"]) / 365.0
        quality = num(r["defect_rate"]) * num(r["cost_per_defect"])
        unit = p + freight + duty + carry + quality
        opts.append({
            "option": r["option"].strip(),
            "unit_price": p,
            "freight": round(freight, 3),
            "duty": round(duty, 3),
            "pipeline_carrying": round(carry, 3),
            "quality_cost": round(quality, 3),
            "tco_per_unit": round(unit, 2),
            "hidden_cost_pct_of_price": round((unit - p) / p * 100, 1) if p else None,
            "annual_tco": round(unit * vol, 0),
        })
    opts.sort(key=lambda o: o["tco_per_unit"])
    for i, o in enumerate(opts):
        o["rank_by_tco"] = i + 1
    low_price = min(opts, key=lambda o: o["unit_price"])["option"] if opts else None
    return {"mode": "tco", "options": opts, "lowest_price_option": low_price,
            "lowest_tco_option": opts[0]["option"] if opts else None,
            "price_and_tco_disagree": bool(opts) and low_price != opts[0]["option"]}


def analyze(rows, mode, **kw):
    res = should_cost(rows, **kw) if mode == "should-cost" else tco(rows)
    res["skill"] = "should-cost-tco"
    res["label"] = "FACT: arithmetic on inputs. ASSUMPTION: overhead, SG&A, margin, duty and defect inputs unless sourced"
    res["note"] = "Draft negotiation input. Sharing a should-cost with a supplier or changing sourcing requires category manager approval."
    return res


def to_markdown(res):
    out = ["# " + ("Should-cost build-up" if res["mode"] == "should-cost" else "TCO comparison"), f"Label: {res['label']}", ""]
    if res["mode"] == "should-cost":
        out += [f"Direct {res['direct_cost']} | Overhead {res['overhead']} | SG&A {res['sga']} | Margin {res['margin']} | Should-cost {res['should_cost']}"]
        if "quoted_price" in res:
            out.append(f"Quoted {res['quoted_price']} | Gap {res['gap']} ({res['gap_pct_of_quote']}% of quote)")
        out += ["", "| Component | Kind | Extended |", "|---|---|---|"]
        out += [f"| {c['component']} | {c['kind']} | {c['extended']} |" for c in res["components"]]
    else:
        out += ["| Rank | Option | Price | Freight | Duty | Carrying | Quality | TCO/unit | Hidden % | Annual TCO |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for o in res["options"]:
            out.append(f"| {o['rank_by_tco']} | {o['option']} | {o['unit_price']} | {o['freight']} | {o['duty']} | {o['pipeline_carrying']} | "
                       f"{o['quality_cost']} | {o['tco_per_unit']} | {o['hidden_cost_pct_of_price']} | {o['annual_tco']:.0f} |")
        out.append("")
        out.append(f"Lowest price: {res['lowest_price_option']} | Lowest TCO: {res['lowest_tco_option']}")
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["should-cost", "tco"], default="should-cost")
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true", help="runs both modes on built-in samples")
    ap.add_argument("--overhead-pct", type=float, default=0.30)
    ap.add_argument("--sga-pct", type=float, default=0.08)
    ap.add_argument("--margin-pct", type=float, default=0.10)
    ap.add_argument("--quoted-price", type=float)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    kw = dict(overhead_pct=a.overhead_pct, sga_pct=a.sga_pct, margin_pct=a.margin_pct, quoted_price=a.quoted_price)
    if a.demo:
        kw["quoted_price"] = a.quoted_price or 42.50
        results = [analyze(load_rows(text=DEMO_SHOULD_COST), "should-cost", **kw), analyze(load_rows(text=DEMO_TCO), "tco")]
    else:
        rows = load_rows(a.input)
        results = [analyze(rows, a.mode, **kw) if a.mode == "should-cost" else analyze(rows, "tco")]
    if a.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
    else:
        print("\n\n".join(to_markdown(r) for r in results))


if __name__ == "__main__":
    main()
