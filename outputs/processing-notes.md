# Processing notes — Task 03

## Source and preservation
- Source: `inputs/practice-data.csv` (24 synthetic records; 5 supplied fields).
- The source file is retained unchanged. The generated cost worksheet is a separate output.
- `inputs/data-dictionary.csv` is retained as supplied. It labels the values fictional but does not define a currency, time period, or pricing basis for `unit_cost`.

## Explicit modelling assumption
To make a reproducible demonstration without inventing provider prices, this project uses **CU (Cost Units)**. For calculation only, `unit_cost` is interpreted as **CU per 1,000 requests**.

`estimated_cost_cu = (requests / 1,000) × unit_cost`

This is a transparent simulation assumption, not an AWS/Azure/GCP tariff, invoice, currency conversion, or real-world quote. The source does not define storage pricing; `storage_gb` is reported as a separate usage metric and is not monetized.

## Budget scenario
The brief asks for budget limits but supplies none. The following configurable scenario caps are synthetic: local = 1,400 CU; preview = 1,800 CU. The source does not specify a billing/reporting period, so these are **per-scenario caps**, not monthly or annual budgets. At 80% utilization the status becomes WARNING; at 100% it becomes EXCEEDED.

## Validation and constraints
- Required columns: component, environment, requests, storage_gb, unit_cost.
- Allowed components: compute, network, storage.
- Allowed environments: local, preview.
- Requests must be whole numbers; requests, storage_gb, and unit_cost must be non-negative.
- Empty data, missing required columns, invalid categories, nonnumeric values, and negative values are rejected. Missing values are not silently imputed.
- Four tests are recorded in `outputs/validation-results.csv`; console evidence is in `evidence/validation-suite.txt`.

## Reproduction
From the project root, run:

```bash
python app/cost_model.py
python tests/run_validation.py
python app/build_workbook.py
```

Outputs are written under `outputs/`. Python 3.10+ is recommended. The workbook is an Excel-compatible `.xlsx`; the CSV outputs remain directly inspectable without spreadsheet software.
