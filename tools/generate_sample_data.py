#!/usr/bin/env python3
"""Generate the synthetic sample datasets served by the local connector (scm-connectors/data).

Deterministic (seeded). Every dataset follows a contract in
scm-connectors/skills/scm-connector-setup/scripts/validate_data_contract.py.
All companies, suppliers, customers and numbers are fictional.

Usage:  python tools/generate_sample_data.py [--out scm-connectors/data] [--seed 42]
"""
import argparse
import csv
import importlib.util
import io
import random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 11, 30)


def months(n, end=(2026, 10)):
    y, m = end
    out = []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return list(reversed(out))


def load_demo(rel_path, attr):
    spec = importlib.util.spec_from_file_location("m", ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, attr)


def write(out_dir, name, header, rows):
    with open(out_dir / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return name, len(rows)


def write_text(out_dir, name, text):
    (out_dir / f"{name}.csv").write_text(text.strip() + "\n", encoding="utf-8")
    return name, len(list(csv.reader(io.StringIO(text.strip())))) - 1


def generate(out_dir, seed=42):
    R = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    skus = [f"SKU-{i:03d}" for i in range(1, 41)]
    suppliers = ["Acme Steel", "Nordic Metals", "Delta Resins", "Polychem", "ChipCore", "BoxCo", "PackRight", "LabelHub", "BearingWorld",
                 "ValveDirect", "ToolMart", "TechSource", "CloudNine", "Smith Advisory", "CleanPro", "FastFreight", "RoadLink", "QuickShip",
                 "Event Masters", "Grand Hotel", "Alpha Components", "Beta Castings", "Gamma Plastics", "Epsilon Supplies", "Orion Chemicals",
                 "Vega Electronics", "Atlas Fasteners", "Summit Packaging", "Harbor Logistics", "Pioneer Tools"]

    # demand_history: 30 SKUs x 18 months, some biased and some intermittent
    rows = []
    for i, s in enumerate(skus[:30]):
        base = R.choice([20, 60, 150, 400, 900])
        bias = 0.25 if i % 7 == 0 else (-0.15 if i % 11 == 0 else 0.0)
        intermittent = i % 9 == 0
        for k, p in enumerate(months(18)):
            season = 1 + 0.2 * ((k % 12) in (9, 10, 11)) - 0.1 * ((k % 12) in (0, 1))
            act = 0 if (intermittent and R.random() < 0.4) else max(0, round(base * season * R.uniform(0.75, 1.25)))
            fc = max(0, round((act if act else base * 0.3) * (1 + bias) * R.uniform(0.85, 1.15)))
            rows.append([s, p, act, fc])
    made.append(write(out_dir, "demand_history", ["sku", "period", "actual", "forecast"], rows))

    rows = []
    for s in skus:
        d = R.choice([500, 2000, 8000, 20000, 60000])
        rows.append([s, d, round(R.uniform(2, 400), 2), R.choice([50, 80, 120, 200]), R.choice([0.18, 0.22, 0.25, 0.30]),
                     R.choice([5, 7, 14, 21, 30, 45]), round(d / 365 * R.uniform(0.2, 0.9), 1), R.choice([0, 1, 2, 5]),
                     R.choice([0.90, 0.95, 0.97, 0.98, 0.99]), round(R.uniform(0.2, 1.6), 2)])
    made.append(write(out_dir, "inventory_params", ["sku", "annual_demand", "unit_cost", "order_cost", "holding_rate", "lead_time_days",
                                                    "daily_demand_std", "lead_time_std_days", "service_level", "demand_cv"], rows))

    rows = []
    for fam, base, cap in (("Beverages", 1000, 1150), ("Snacks", 650, 720), ("Dairy", 420, 450), ("Frozen", 300, 360)):
        for k, p in enumerate(["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]):
            stat = round(base * R.uniform(0.9, 1.1))
            sales = round(stat * R.uniform(0.95, 1.30))
            mkt = round(stat * R.uniform(0.95, 1.25))
            cons = round((stat + sales + mkt) / 3 * R.uniform(0.97, 1.05))
            reason = R.choice(["", "", "Promotion confirmed", "Customer forecast received", ""]) if abs(cons - stat) / stat > 0.1 else ""
            actual = round(stat * R.uniform(0.9, 1.15)) if k < 4 else ""
            rows.append([fam, p, stat, sales, mkt, cons, reason, cap, actual])
    made.append(write(out_dir, "sop_plan", ["family", "period", "statistical", "sales_input", "marketing_input", "consensus",
                                            "override_reason", "capacity", "actual"], rows))

    descs = {"Acme Steel": "Hot rolled steel coil", "Nordic Metals": "Steel bar stock", "Delta Resins": "PP resin pellets",
             "Polychem": "Polymer additive", "Orion Chemicals": "Industrial chemical", "BoxCo": "Corrugated cartons",
             "PackRight": "Stretch film", "Summit Packaging": "Pallet and packaging", "LabelHub": "Product labels",
             "BearingWorld": "Bearing and spare parts", "ValveDirect": "Valve maintenance kit", "ToolMart": "Hand tool",
             "Pioneer Tools": "Pump spare", "TechSource": "Laptop refresh", "CloudNine": "SaaS license", "Vega Electronics": "Monitor",
             "Smith Advisory": "Consulting engagement", "CleanPro": "Janitorial cleaning", "FastFreight": "Inbound freight",
             "RoadLink": "Trucking LTL", "QuickShip": "Courier shipping", "Harbor Logistics": "Warehouse handling",
             "Event Masters": "Trade show event", "Grand Hotel": "Hotel stay", "Atlas Fasteners": "Fasteners assortment"}
    rows = []
    for i in range(800):
        sup = R.choices(list(descs), weights=[30, 8, 20, 5, 6, 10, 4, 3, 2, 3, 2, 2, 2, 6, 4, 4, 2, 6, 4, 2, 2, 3, 2, 1, 2])[0]
        amt = round(R.lognormvariate(8, 1.1), 2)
        po = "" if R.random() < (0.35 if amt < 2000 else 0.08) else f"PO-{10000 + i}"
        rows.append([sup, descs[sup], amt, R.choice(["Plant 1", "Plant 2", "HQ", "DC East"]), po])
    made.append(write(out_dir, "spend_lines", ["supplier", "description", "amount", "business_unit", "po_number"], rows))

    made.append(write_text(out_dir, "should_cost_bom", load_demo("scm-procurement/skills/should-cost-tco/scripts/should_cost.py", "DEMO_SHOULD_COST")))
    made.append(write_text(out_dir, "tco_options", load_demo("scm-procurement/skills/should-cost-tco/scripts/should_cost.py", "DEMO_TCO")))
    made.append(write_text(out_dir, "bids", load_demo("scm-procurement/skills/sourcing-event-evaluation/scripts/bid_evaluation.py", "DEMO_CSV")))
    made.append(write_text(out_dir, "supplier_onboarding", load_demo("scm-procurement/skills/supplier-onboarding-due-diligence/scripts/onboarding_check.py", "DEMO_CSV")))

    rows = []
    for s in suppliers[20:28] + suppliers[:5]:
        late_p, short_p, rej = R.uniform(0.02, 0.35), R.uniform(0.0, 0.2), R.uniform(0, 0.02)
        for j in range(20):
            prom = date(2026, 6, 1) + timedelta(days=7 * j)
            deliv = prom + timedelta(days=R.randint(1, 6) if R.random() < late_p else 0)
            q = R.choice([100, 200, 500, 1000])
            recv = q - (R.randint(1, max(1, q // 10)) if R.random() < short_p else 0)
            price = round(R.uniform(2, 80), 2)
            inv = round(price * (1 + (R.choice([0.01, 0.02, 0.03]) if R.random() < 0.15 else 0)), 2)
            rows.append([s, f"{s[:3].upper()}-{j + 1:03d}", prom.isoformat(), deliv.isoformat(), q, recv, round(recv * rej * R.random()), price, inv])
    made.append(write(out_dir, "supplier_deliveries", ["supplier", "po_line", "promised_date", "delivered_date", "qty_ordered", "qty_received",
                                                       "qty_rejected", "po_price", "invoice_price"], rows))

    rows = []
    cats = {"Office supplies": ["OfficeHub", "StaplesPlus"], "IT hardware": ["TechSource", "Vega Electronics"], "Marketing print": ["PrintWorks", "QuickPrint"],
            "Software": ["CloudNine"], "Consulting": ["Smith Advisory"], "MRO": ["BearingWorld", "ToolMart"]}
    contract = {"OfficeHub", "TechSource", "PrintWorks", "CloudNine", "Smith Advisory", "BearingWorld"}
    people = ["j.doe", "a.khan", "m.lee", "s.roy", "p.gupta", "r.ito"]
    for i in range(200):
        cat = R.choice(list(cats))
        sup = R.choice(cats[cat])
        amt = round(R.lognormvariate(8.3, 1.2), 2)
        need = 1 if amt <= 5000 else 2 if amt <= 25000 else 3 if amt <= 100000 else 4
        lvl = need if R.random() > 0.06 else max(1, need - 1)
        rows.append([f"R-{i + 1:04d}", (date(2026, 9, 1) + timedelta(days=R.randint(0, 80))).isoformat(), R.choice(people), sup, cat, amt, lvl,
                     "yes" if sup in contract else "no"])
    for k in range(3):  # planted split purchase
        rows.append([f"R-S{k + 1}", (date(2026, 10, 20) + timedelta(days=2 * k)).isoformat(), "m.lee", "QuickPrint", "Marketing print", 4700 + 100 * k, 1, "no"])
    made.append(write(out_dir, "requisitions", ["req_id", "date", "requester", "supplier", "category", "amount", "approver_level", "contract_supplier"], rows))

    rows = []
    for i in range(150):
        sup = R.choice(suppliers[20:28])
        inv_no = f"{sup[:2].upper()}-{5000 + i}"
        d = (date(2026, 10, 1) + timedelta(days=R.randint(0, 50))).isoformat()
        for ln in range(1, R.randint(1, 3) + 1):
            q, p = R.choice([50, 100, 200, 500]), round(R.uniform(2, 120), 2)
            rec, iq, ip = q, q, p
            u = R.random()
            if u < 0.06:
                ip = round(p * R.uniform(1.03, 1.08), 2)
            elif u < 0.09:
                rec = round(q * 0.8)
            elif u < 0.11:
                rec = 0
            rows.append([f"INV-{i + 1:04d}", sup, inv_no, d, f"PO-{2000 + i}", ln, q, p, rec, iq, ip])
    rows += [[f"INV-D{k}", r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]] for k, r in enumerate(rows[:2], start=1)]
    made.append(write(out_dir, "invoice_lines", ["invoice_id", "supplier", "invoice_number", "invoice_date", "po_id", "line", "po_qty", "po_price",
                                                 "received_qty", "inv_qty", "inv_price"], rows))

    lanes = ["CHI-DAL", "CHI-ATL", "LAX-SEA", "NYC-BOS", "HOU-PHX", "ATL-MIA", "DEN-SLC", "DAL-HOU"]
    carriers = ["RoadLink", "FastFreight", "SouthWay", "PacificLine", "CoastExpress", "TruckOne"]
    rate_rows, contract_rows = [], []
    for ln in lanes:
        for c in R.sample(carriers, 3):
            mode = "FTL" if c == "TruckOne" else "LTL"
            rate = round(R.uniform(0.18, 0.24), 2) if mode == "FTL" else round(R.uniform(0.36, 0.60), 2)
            minc = 1400 if mode == "FTL" else R.choice([170, 180, 200, 220])
            rate_rows.append([ln, c, mode, rate, minc, R.choice([1, 2, 3, 4]), R.choice([86, 88, 90, 92, 94, 96, 98])])
            contract_rows.append([c, ln, rate, minc, R.choice([16, 17, 18, 19]), R.choice(["LIFTGATE:75;DETENTION:100", "LIFTGATE:80", "INSIDE:90"])])
    made.append(write(out_dir, "lane_rates", ["lane", "carrier", "mode", "rate_per_kg", "min_charge", "transit_days", "on_time_pct"], rate_rows))
    made.append(write(out_dir, "freight_contracts", ["carrier", "lane", "rate_per_kg", "min_charge", "fuel_pct", "approved_accessorials"], contract_rows))
    made.append(write(out_dir, "shipments_plan", ["shipment_id", "lane", "weight_kg", "max_transit_days"],
                      [[f"S-{i + 1:04d}", R.choice(lanes), R.choice([150, 300, 600, 1200, 4000, 9000]), R.choice([2, 3, 4, 5])] for i in range(120)]))

    rows = []
    for i in range(200):
        c = R.choice(contract_rows)
        w = R.choice([200, 350, 600, 1200, 2500])
        lh = max(c[3], w * c[2])
        fuel = lh * c[4] / 100
        code, acc = "", 0
        u = R.random()
        if u < 0.10:
            lh *= R.uniform(1.04, 1.12)
        elif u < 0.16:
            code, acc = "RESIDENTIAL", 65
        elif u < 0.24:
            code, acc = "LIFTGATE", R.choice([75, 80, 95])
        rows.append([f"F-{3000 + i}", c[0], f"S-{i + 1:04d}", c[1], w, round(lh, 2), round(fuel, 2), code, acc, "no" if R.random() < 0.04 else "yes"])
    rows.append(["F-DUP1"] + rows[5][1:])
    rows.append([f"F-{3300}", "MysteryCarrier", "S-9999", "CHI-DAL", 500, 250, 45, "", 0, "yes"])
    made.append(write(out_dir, "freight_invoices", ["invoice_id", "carrier", "shipment_id", "lane", "weight_kg", "billed_linehaul", "billed_fuel",
                                                    "accessorial_code", "billed_accessorial", "pod"], rows))

    rows = []
    customers = ["MegaMart", "CityPharma", "HomeGoods", "AutoParts Co", "GlobalTech", "FreshFoods"]
    base = datetime(2026, 11, 30, 9, 0)
    for i in range(80):
        planned = base + timedelta(hours=R.randint(-12, 96))
        delay = R.choice([0, 0, 0, 0, 1, 3, 6, 12, 30, 48]) if R.random() < 0.6 else 0
        last = base - timedelta(hours=R.choice([1, 2, 4, 8, 14, 20, 30]))
        status = "held" if R.random() < 0.05 else "in_transit"
        rows.append([f"SH-{1000 + i}", R.choice(customers), R.choice([1, 2, 2, 3, 3]), R.choice([5000, 12000, 30000, 85000, 150000]),
                     planned.strftime("%Y-%m-%dT%H:%M"), (planned + timedelta(hours=delay)).strftime("%Y-%m-%dT%H:%M"),
                     last.strftime("%Y-%m-%dT%H:%M"), status, "Customs document query" if status == "held" else ""])
    made.append(write(out_dir, "shipment_tracking", ["shipment_id", "customer", "priority", "value", "planned_eta", "current_eta",
                                                     "last_event_time", "status", "hold_reason"], rows))

    made.append(write_text(out_dir, "trade_lines", load_demo("scm-logistics/skills/customs-trade-compliance/scripts/trade_doc_check.py", "DEMO_CSV")))

    rows = [[f"SO-{i + 1:04d}", R.choice(customers), R.choice([1, 2, 2, 3]), R.choice(skus[:25]), R.choice([10, 20, 50, 100, 200]),
             (AS_OF + timedelta(days=R.randint(1, 14))).isoformat()] for i in range(120)]
    made.append(write(out_dir, "orders", ["order_id", "customer", "priority", "sku", "qty", "requested_date"], rows))
    rows = []
    for s in skus[:25]:
        oh = R.choice([0, 100, 300, 800, 1500])
        inb = R.choice([0, 0, 200, 500])
        rows.append([s, oh, round(oh * R.uniform(0, 0.4)), inb, (AS_OF + timedelta(days=R.randint(2, 12))).isoformat() if inb else ""])
    made.append(write(out_dir, "inventory_position", ["sku", "on_hand", "allocated", "inbound_qty", "inbound_date"], rows))

    rows = []
    for i in range(100):
        asn = R.choice([100, 200, 500, 1000])
        rec = asn + (R.choice([-20, -10, -5, 5, 10]) if R.random() < 0.15 else 0)
        arr = datetime(2026, 11, 27, 6, 0) + timedelta(hours=R.randint(0, 70))
        put = "" if R.random() < 0.05 else (arr + timedelta(hours=R.uniform(1.5, 20))).strftime("%Y-%m-%dT%H:%M")
        exp = "" if R.random() < 0.3 else (AS_OF + timedelta(days=R.randint(10, 600))).isoformat()
        rows.append([f"ASN-{600 + i // 3}", f"PO-{3000 + i // 3}", skus[i % len(skus)], asn, rec, R.choice([0] * 12 + [2, 5]),
                     "" if (exp and R.random() < 0.05) else f"L{2500 + i}", exp, arr.strftime("%Y-%m-%dT%H:%M"), put])
    made.append(write(out_dir, "asn_receipts", ["asn_id", "po_id", "sku", "asn_qty", "received_qty", "damaged_qty", "lot", "expiry_date",
                                                "arrival_time", "putaway_time"], rows))

    rows = []
    for i in range(200):
        cls = R.choices(["A", "B", "C"], weights=[2, 3, 5])[0]
        sq = R.choice([0, 20, 60, 150, 400, 1000])
        cq = sq if R.random() < 0.8 else max(0, sq + R.choice([-30, -10, -3, -1, 1, 4, 12]))
        rows.append([f"{cls}-{i // 10:02d}-{i % 10:02d}", R.choice(skus), cls, sq, cq, round(R.uniform(1, 300), 2)])
    made.append(write(out_dir, "cycle_counts", ["location", "sku", "abc_class", "system_qty", "counted_qty", "unit_cost"], rows))

    cut = {"UPS": "10:00", "FedEx": "11:30", "LTL-RoadLink": "15:00", "USPS": "14:00"}
    rows = []
    for i in range(150):
        c = R.choice(list(cut))
        rows.append([f"O-{i + 1:04d}", R.choice([2, 4, 6, 10, 15, 25]), c, cut[c], R.choice(["Z1", "Z2", "Z3", "Z4"]), R.choice([1, 2, 3])])
    made.append(write(out_dir, "wave_orders", ["order_id", "lines", "carrier", "cutoff", "zone", "priority"], rows))

    reasons = ["changed mind", "wrong size", "defective", "damaged in transit", "not as described", "late delivery"]
    rows = []
    for i in range(150):
        reason = R.choice(reasons)
        cond = {"defective": "defective", "damaged in transit": "damaged"}.get(reason, R.choice(["new", "new", "opened"]))
        cost = round(R.uniform(5, 300), 2)
        rows.append([f"RMA-{i + 1:04d}", R.choice(skus), reason, cond, R.randint(1, 120), cost, round(cost * R.uniform(1.4, 2.1), 2),
                     "yes" if R.random() < 0.5 else "no"])
    made.append(write(out_dir, "returns", ["rma", "sku", "reason", "condition", "days_since_purchase", "unit_cost", "resale_value", "vendor_rtv_eligible"], rows))

    rows = []
    cat_of = {s: R.choice(["Raw materials", "Electronics", "Packaging", "MRO", "Logistics", "Software"]) for s in suppliers}
    for s in suppliers:
        single = R.random() < 0.25
        rows.append([s, cat_of[s], round(R.lognormvariate(13, 1.0)), "yes" if single else "no", R.randint(1, 5), R.randint(1, 5),
                     R.choice([78, 84, 88, 91, 94, 97, 99]), R.randint(1, 5), "yes" if R.random() < 0.1 else "no", 0 if single and R.random() < 0.5 else R.randint(0, 3)])
    made.append(write(out_dir, "supplier_risk", ["supplier", "category", "annual_spend", "single_source", "country_risk", "financial_risk", "otif_pct",
                                                 "cyber_risk", "esg_issue", "alt_suppliers_qualified"], rows))

    rows = []
    for c, drift, vol in (("steel", 0.012, 0.02), ("aluminum", 0.006, 0.025), ("resin", -0.008, 0.02), ("diesel", 0.004, 0.05), ("corrugate", 0.002, 0.01)):
        v = 100.0
        for m in months(24):
            rows.append([c, m, round(v, 2)])
            v *= 1 + drift + R.gauss(0, vol)
    made.append(write(out_dir, "commodity_index", ["commodity", "month", "index"], rows))

    rows = []
    for i in range(250):
        for ln in range(1, R.randint(1, 3) + 1):
            q = R.choice([5, 10, 20, 50])
            prom = date(2026, 10, 1) + timedelta(days=R.randint(0, 45))
            rows.append([f"SO-{5000 + i}", ln, q, q if R.random() < 0.94 else q - R.randint(1, max(1, q // 4)), prom.isoformat(),
                         (prom + timedelta(days=0 if R.random() < 0.9 else R.randint(1, 4))).isoformat(),
                         "yes" if R.random() < 0.02 else "no", "yes" if R.random() < 0.03 else "no"])
    made.append(write(out_dir, "order_lines_kpi", ["order_id", "line", "qty_ordered", "qty_shipped", "promised_date", "delivered_date", "damaged", "invoice_error"], rows))

    made.append(write_text(out_dir, "ai_use_cases", load_demo("scm-ai-ops/skills/scm-ai-opportunity-scan/scripts/opportunity_matrix.py", "DEMO_CSV")))
    made.append(write_text(out_dir, "roi_scenarios", load_demo("scm-ai-ops/skills/scm-ai-evaluation-roi/scripts/roi_calc.py", "DEMO_CSV")))
    return made


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "scm-connectors" / "data"))
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    made = generate(Path(a.out), a.seed)
    for name, n in made:
        print(f"{name}.csv  {n} rows")


if __name__ == "__main__":
    main()
