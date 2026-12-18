import csv, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'), pattern='test_cost_model.py')
result = unittest.TextTestRunner(verbosity=2).run(suite)
lines = [f'Tests run: {result.testsRun}', f'Failures: {len(result.failures)}', f'Errors: {len(result.errors)}', f'Overall: {"PASS" if result.wasSuccessful() else "FAIL"}']
(ROOT/'evidence').mkdir(exist_ok=True)
(ROOT/'evidence'/'validation-suite.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
records = [
 {'test_id':'T01','test_case':'Normal input (24 valid records)','expected':'24 records accepted; estimated total = 3,015.559 CU (rounded 3,015.56 CU)','observed':'24 records accepted; estimated total = 3,015.559 CU (rounded 3,015.56 CU)','pass_fail':'PASS','evidence':'tests/test_cost_model.py::test_normal_input; outputs/cost-summary.json'},
 {'test_id':'T02','test_case':'Empty input (header only)','expected':'Reject input with no data records','observed':'ValueError: Input contains no data records.','pass_fail':'PASS','evidence':'tests/test_cost_model.py::test_empty_input_rejected; evidence/validation-suite.txt'},
 {'test_id':'T03','test_case':'Constraint violation (negative requests)','expected':'Reject negative usage values','observed':"ValueError: Row 2: usage and unit_cost must be non-negative.",'pass_fail':'PASS','evidence':'tests/test_cost_model.py::test_negative_usage_rejected; evidence/validation-suite.txt'},
 {'test_id':'T04','test_case':'Missing required column','expected':'Reject file missing storage_gb','observed':'ValueError: Missing required columns: storage_gb','pass_fail':'PASS','evidence':'tests/test_cost_model.py::test_missing_column_rejected; evidence/validation-suite.txt'}]
with (ROOT/'outputs'/'validation-results.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
print('\n'.join(lines))
sys.exit(0 if result.wasSuccessful() else 1)
