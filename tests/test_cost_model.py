import csv, tempfile, unittest
from pathlib import Path
from app.cost_model import load_and_validate, calculate, REQUIRED

class CostModelTests(unittest.TestCase):
    def write_temp(self, header, rows):
        f = tempfile.NamedTemporaryFile(mode='w', newline='', encoding='utf-8', suffix='.csv', delete=False)
        w = csv.writer(f); w.writerow(header); w.writerows(rows); f.close()
        self.addCleanup(lambda: Path(f.name).unlink(missing_ok=True))
        return Path(f.name)

    def test_normal_input(self):
        rows = load_and_validate(Path(__file__).resolve().parents[1] / 'inputs' / 'practice-data.csv')
        self.assertEqual(len(rows), 24)
        self.assertAlmostEqual(sum(x['estimated_cost_cu'] for x in calculate(rows)), 3015.559, places=3)

    def test_empty_input_rejected(self):
        p = self.write_temp(REQUIRED, [])
        with self.assertRaisesRegex(ValueError, 'no data records'):
            load_and_validate(p)

    def test_negative_usage_rejected(self):
        p = self.write_temp(REQUIRED, [['compute','local',-1,2,10]])
        with self.assertRaisesRegex(ValueError, 'non-negative'):
            load_and_validate(p)

    def test_missing_column_rejected(self):
        p = self.write_temp(['component','environment','requests','unit_cost'], [['compute','local',10,1]])
        with self.assertRaisesRegex(ValueError, 'Missing required columns'):
            load_and_validate(p)

if __name__ == '__main__': unittest.main(verbosity=2)
