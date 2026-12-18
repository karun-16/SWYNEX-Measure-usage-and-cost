"""Synthetic usage-to-cost model for SWYNEX Cloud Computing Internship Task 03."""
from __future__ import annotations
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "inputs" / "practice-data.csv"
OUTPUT = ROOT / "outputs"
REQUIRED = ["component", "environment", "requests", "storage_gb", "unit_cost"]
ALLOWED_COMPONENTS = {"compute", "network", "storage"}
ALLOWED_ENVIRONMENTS = {"local", "preview"}
# Synthetic scenario caps only. No billing period was supplied in the task files.
BUDGET_CAPS_CU = {"local": 1400.0, "preview": 1800.0}
WARNING_THRESHOLD = 0.80

def load_and_validate(path: Path):
    if not path.exists():
        raise ValueError(f"Input file not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("Input is empty or has no header.")
        missing = [c for c in REQUIRED if c not in reader.fieldnames]
        if missing:
            raise ValueError("Missing required columns: " + ", ".join(missing))
        rows = list(reader)
    if not rows:
        raise ValueError("Input contains no data records.")
    clean = []
    for n, row in enumerate(rows, start=2):
        component = (row.get("component") or "").strip().lower()
        environment = (row.get("environment") or "").strip().lower()
        if component not in ALLOWED_COMPONENTS:
            raise ValueError(f"Row {n}: invalid component '{component}'.")
        if environment not in ALLOWED_ENVIRONMENTS:
            raise ValueError(f"Row {n}: invalid environment '{environment}'.")
        try:
            requests = int(row["requests"])
            storage_gb = float(row["storage_gb"])
            unit_cost = float(row["unit_cost"])
        except (TypeError, ValueError):
            raise ValueError(f"Row {n}: requests, storage_gb and unit_cost must be numeric.")
        if requests < 0 or storage_gb < 0 or unit_cost < 0:
            raise ValueError(f"Row {n}: usage and unit_cost must be non-negative.")
        clean.append({
            "component": component, "environment": environment,
            "requests": requests, "storage_gb": storage_gb, "unit_cost": unit_cost
        })
    return clean

def calculate(rows):
    result = []
    for i, row in enumerate(rows, start=1):
        # Documented simulation assumption: unit_cost is CU per 1,000 requests.
        estimated = (row["requests"] / 1000.0) * row["unit_cost"]
        result.append({**row, "record_id": f"R{i:02d}", "estimated_cost_cu": round(estimated, 4)})
    return result

def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def build_outputs(rows):
    OUTPUT.mkdir(exist_ok=True)
    priced = calculate(rows)
    fields = ["record_id", *REQUIRED, "estimated_cost_cu"]
    write_csv(OUTPUT / "cost-worksheet.csv", priced, fields)

    env = defaultdict(lambda: {"records": 0, "requests": 0, "storage_gb": 0.0, "cost_cu": 0.0})
    comp = defaultdict(lambda: {"records": 0, "requests": 0, "storage_gb": 0.0, "cost_cu": 0.0})
    for r in priced:
        for bucket, key in ((env, r["environment"]), (comp, r["component"])):
            bucket[key]["records"] += 1
            bucket[key]["requests"] += r["requests"]
            bucket[key]["storage_gb"] += r["storage_gb"]
            bucket[key]["cost_cu"] += r["estimated_cost_cu"]
    summary = {
        "record_count": len(priced),
        "total_requests": sum(r["requests"] for r in priced),
        "total_storage_gb": round(sum(r["storage_gb"] for r in priced), 2),
        "total_estimated_cost_cu": round(sum(r["estimated_cost_cu"] for r in priced), 2),
        "by_environment": {k: {**v, "storage_gb": round(v["storage_gb"], 2), "cost_cu": round(v["cost_cu"], 2)} for k,v in sorted(env.items())},
        "by_component": {k: {**v, "storage_gb": round(v["storage_gb"], 2), "cost_cu": round(v["cost_cu"], 2)} for k,v in sorted(comp.items())},
    }
    budget_rows = []
    for environment, cap in BUDGET_CAPS_CU.items():
        actual = env[environment]["cost_cu"]
        utilization = actual / cap if cap else 0
        status = "EXCEEDED" if utilization >= 1 else ("WARNING" if utilization >= WARNING_THRESHOLD else "WITHIN BUDGET")
        budget_rows.append({
            "environment": environment, "actual_estimated_cost_cu": round(actual,2),
            "synthetic_budget_cap_cu": round(cap,2), "utilization_pct": round(utilization*100,2),
            "status": status, "warning_threshold_pct": WARNING_THRESHOLD*100
        })
    summary["budget"] = {
        "total_actual_cost_cu": round(sum(x["actual_estimated_cost_cu"] for x in budget_rows),2),
        "total_synthetic_budget_cap_cu": round(sum(x["synthetic_budget_cap_cu"] for x in budget_rows),2),
        "environments": budget_rows
    }
    (OUTPUT / "cost-summary.json").write_text(__import__("json").dumps(summary, indent=2), encoding="utf-8")
    write_csv(OUTPUT / "budget-monitor.csv", budget_rows, list(budget_rows[0].keys()))
    return priced, summary

def main():
    rows = load_and_validate(INPUT)
    priced, summary = build_outputs(rows)
    print(f"Input records: {len(rows)}")
    print(f"Total requests: {summary['total_requests']:,}")
    print(f"Total storage usage: {summary['total_storage_gb']:.2f} GB")
    print(f"Estimated cost: {summary['total_estimated_cost_cu']:.2f} CU")
    for b in summary["budget"]["environments"]:
        print(f"Budget {b['environment']}: {b['actual_estimated_cost_cu']:.2f}/{b['synthetic_budget_cap_cu']:.2f} CU ({b['utilization_pct']:.2f}%) - {b['status']}")
    print("Generated outputs/cost-worksheet.csv, outputs/cost-summary.json, outputs/budget-monitor.csv")

if __name__ == "__main__":
    main()
