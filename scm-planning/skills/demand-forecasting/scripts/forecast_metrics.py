#!/usr/bin/env python3
"""Forecast accuracy, bias, tracking signal and forecast value added (FVA).

Part of scm-agent-skills (MIT). Standard library only.

Input CSV columns: sku, period, actual, forecast
  period sorts lexically (use YYYY-MM or a zero-padded index).

Definitions (all computed from the input, so they are FACT-labelled outputs):
  WAPE      = sum(|forecast - actual|) / sum(actual) * 100
  MAPE      = mean(|forecast - actual| / actual) * 100, periods with actual = 0 excluded
  Bias %    = sum(forecast - actual) / sum(actual) * 100  (positive = over-forecast)
  MAD       = mean(|actual - forecast|)
  Tracking  = sum(actual - forecast) / MAD  (outside +/-4 suggests systematic bias)
  FVA (pts) = WAPE(naive) - WAPE(forecast); naive = previous period actual
  SES next  = simple exponential smoothing of actuals with alpha (a baseline, ESTIMATE)

Usage:
  python forecast_metrics.py --demo
  python forecast_metrics.py --input history.csv --wape-threshold 30 --json
"""
import argparse
import csv
import io
import json
from collections import defaultdict

DEMO_CSV = """sku,period,actual,forecast
SKU-A,2026-01,120,110
SKU-A,2026-02,130,125
SKU-A,2026-03,125,140
SKU-A,2026-04,140,135
SKU-A,2026-05,150,145
SKU-A,2026-06,145,150
SKU-B,2026-01,40,60
SKU-B,2026-02,35,58
SKU-B,2026-03,50,55
SKU-B,2026-04,30,57
SKU-B,2026-05,45,60
SKU-B,2026-06,38,59
SKU-C,2026-01,0,5
SKU-C,2026-02,12,6
SKU-C,2026-03,3,6
SKU-C,2026-04,0,6
SKU-C,2026-05,15,6
SKU-C,2026-06,4,6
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


def _metrics(actuals, forecasts):
    n = len(actuals)
    sum_a = sum(actuals)
    abs_err = [abs(f - a) for a, f in zip(actuals, forecasts)]
    wape = sum(abs_err) / sum_a * 100 if sum_a else None
    ape = [abs(f - a) / a * 100 for a, f in zip(actuals, forecasts) if a != 0]
    mape = sum(ape) / len(ape) if ape else None
    bias = sum(f - a for a, f in zip(actuals, forecasts)) / sum_a * 100 if sum_a else None
    mad = sum(abs_err) / n if n else 0
    ts = sum(a - f for a, f in zip(actuals, forecasts)) / mad if mad else None
    return {
        "periods": n,
        "sum_actual": round(sum_a, 2),
        "wape_pct": None if wape is None else round(wape, 2),
        "mape_pct": None if mape is None else round(mape, 2),
        "mape_excluded_zero_periods": n - len(ape),
        "bias_pct": None if bias is None else round(bias, 2),
        "mad": round(mad, 2),
        "tracking_signal": None if ts is None else round(ts, 2),
    }


def _ses(series, alpha):
    level = series[0]
    for value in series[1:]:
        level = alpha * value + (1 - alpha) * level
    return level


def analyze(rows, wape_threshold=30.0, alpha=0.3):
    by_sku = defaultdict(list)
    for r in rows:
        by_sku[r["sku"].strip()].append((r["period"].strip(), num(r["actual"]), num(r["forecast"])))
    skus, all_a, all_f, all_na, all_nf = [], [], [], [], []
    for sku in sorted(by_sku):
        series = sorted(by_sku[sku])
        actuals = [a for _, a, _ in series]
        forecasts = [f for _, _, f in series]
        m = _metrics(actuals, forecasts)
        # Naive comparison on periods 2..n
        if len(actuals) > 1:
            naive = actuals[:-1]
            act2, fc2 = actuals[1:], forecasts[1:]
            w_naive = _metrics(act2, naive)["wape_pct"]
            w_fc = _metrics(act2, fc2)["wape_pct"]
            m["fva_points_vs_naive"] = None if None in (w_naive, w_fc) else round(w_naive - w_fc, 2)
            all_na += act2
            all_nf += naive
        else:
            m["fva_points_vs_naive"] = None
        m["ses_next_period_estimate"] = round(_ses(actuals, alpha), 2)
        flags = []
        if m["wape_pct"] is not None and m["wape_pct"] > wape_threshold:
            flags.append(f"WAPE above {wape_threshold}%")
        if m["tracking_signal"] is not None and abs(m["tracking_signal"]) > 4:
            flags.append("tracking signal outside +/-4 (systematic bias)")
        if m["fva_points_vs_naive"] is not None and m["fva_points_vs_naive"] < 0:
            flags.append("forecast worse than naive (negative FVA)")
        if m["mape_excluded_zero_periods"]:
            flags.append("intermittent demand: MAPE unreliable, use WAPE")
        m["sku"] = sku
        m["flags"] = flags
        skus.append(m)
        all_a += actuals
        all_f += forecasts
    total = _metrics(all_a, all_f)
    if all_na:
        fc_overlap = []
        for sku in sorted(by_sku):
            series = sorted(by_sku[sku])
            fc_overlap += [f for _, _, f in series][1:]
        total["fva_points_vs_naive"] = round(
            _metrics(all_na, all_nf)["wape_pct"] - _metrics(all_na, fc_overlap)["wape_pct"], 2
        )
    total["tracking_signal"] = None  # only meaningful per SKU; summing errors across SKUs hides offsetting bias
    return {
        "skill": "demand-forecasting",
        "label": "FACT: computed from the input rows",
        "parameters": {"wape_threshold_pct": wape_threshold, "ses_alpha": alpha},
        "portfolio": total,
        "skus": skus,
        "note": "Draft analysis. Publishing a forecast or changing planning parameters requires human approval.",
    }


def to_markdown(res):
    p = res["portfolio"]
    out = [
        "# Forecast accuracy report",
        f"Label: {res['label']}",
        "",
        f"Portfolio: WAPE {p['wape_pct']}% | Bias {p['bias_pct']}% | FVA vs naive {p.get('fva_points_vs_naive')} pts | Tracking signal: see per-SKU rows",
        "",
        "| SKU | Periods | WAPE % | MAPE % | Bias % | Tracking | FVA pts | SES next (ESTIMATE) | Flags |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in res["skus"]:
        out.append(
            f"| {s['sku']} | {s['periods']} | {s['wape_pct']} | {s['mape_pct']} | {s['bias_pct']} | "
            f"{s['tracking_signal']} | {s['fva_points_vs_naive']} | {s['ses_next_period_estimate']} | {'; '.join(s['flags']) or 'none'} |"
        )
    out += ["", res["note"]]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="CSV with sku, period, actual, forecast")
    ap.add_argument("--demo", action="store_true", help="run on the built-in sample")
    ap.add_argument("--wape-threshold", type=float, default=30.0)
    ap.add_argument("--alpha", type=float, default=0.3)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.input and not a.demo:
        ap.error("use --input FILE or --demo")
    rows = load_rows(a.input) if a.input else load_rows(text=DEMO_CSV)
    res = analyze(rows, a.wape_threshold, a.alpha)
    print(json.dumps(res, indent=2) if a.json else to_markdown(res))


if __name__ == "__main__":
    main()
