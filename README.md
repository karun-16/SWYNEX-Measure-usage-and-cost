# SWYNEX — Task 03: Measure Usage and Cost

A local, synthetic-data exercise for estimating usage-based cost and monitoring scenario budget limits. No cloud account, paid service, credentials, production system, or real customer data is used.

## Deliverable
- **Cost worksheet:** `outputs/cost-worksheet.xlsx` (record-level calculations, summary, and budget monitor)
- Machine-readable detail: `outputs/cost-worksheet.csv`
- Summary: `outputs/cost-summary.json`
- Budget status: `outputs/budget-monitor.csv`
- Validation: `outputs/validation-results.csv` and `evidence/validation-suite.txt`

## Input-to-output workflow
1. Read the unchanged synthetic source `inputs/practice-data.csv` (24 records).
2. Validate its schema, categories, numeric types, and non-negative constraints.
3. Calculate each record's estimated cost under the explicitly stated CU assumption.
4. Aggregate usage and estimated cost by environment and component.
5. Compare environment totals with the illustrative scenario caps and write the worksheet and reports.

## Cost formula and assumptions
The supplied dictionary describes `unit_cost` as a fictional practice value but gives no currency, time period, or pricing basis. For a consistent demonstration only, this project interprets it as **CU per 1,000 requests**:

`Estimated cost (CU) = (requests / 1,000) × unit_cost`

CU means Cost Units, not INR, USD, or a cloud-provider billing currency. `storage_gb` is reported separately because the supplied data does not include a storage price. No storage charge is fabricated.

## Budget limits
The task asks for limits but does not supply them. The project therefore uses clearly labelled, configurable synthetic scenario caps: local 1,400 CU and preview 1,800 CU. These are not monthly/annual budgets because no reporting period is specified. Status rules: WARNING at 80% to below 100%; EXCEEDED at or above 100%; otherwise WITHIN BUDGET.

## Reproduce
Requires Python 3.10+ and `openpyxl` for the workbook. From the repository root:

```bash
python -m pip install openpyxl
python app/cost_model.py
python tests/run_validation.py
python app/build_workbook.py
```

## Validation
Four automated cases cover normal data, empty input, negative requests, and a missing required column. Expected and observed outcomes are recorded in `outputs/validation-results.csv`; test-run evidence is in `evidence/validation-suite.txt`.

## Limitations
This is an educational estimate, not actual cloud billing. No provider, region, SKU, currency, billing interval, free tier, tax, discount, egress rate, or storage price is provided. The cost estimate should not be used for procurement or financial decisions. Change the documented assumptions and scenario caps if a real pricing model is later supplied.

## Repository structure
```text
inputs/       supplied synthetic source, dictionary, JSON example, validation template
app/          cost calculation and workbook generation
outputs/      cost worksheet, aggregates, budget monitor, validation results
 tests/       automated validation cases
 evidence/    reproducible test log
```
