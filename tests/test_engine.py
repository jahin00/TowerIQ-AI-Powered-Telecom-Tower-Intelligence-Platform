"""Engine tests — stdlib unittest, no pytest required.

Run: python -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from toweriq_engine import TowerIQEngine  # noqa: E402

DB = Path(__file__).resolve().parents[1] / "database" / "toweriq.db"


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TowerIQEngine(DB)

    def tearDown(self):
        self.engine.close()

    def test_read_only_validation(self):
        self.assertTrue(self.engine.validate_sql("SELECT 1")[0])
        self.assertFalse(
            self.engine.validate_sql("DELETE FROM tower_operations_raw")[0])
        self.assertFalse(
            self.engine.validate_sql("SELECT 1; DROP TABLE towers")[0])

    def test_decliners_and_quality(self):
        self.assertEqual(len(self.engine.top_decliners(5)), 5)
        q = self.engine.quality_summary()
        self.assertEqual(q["raw_rows"], 12120)
        self.assertEqual(q["clean_rows"], 12000)
        self.assertEqual(q["quality_flagged_rows"], 496)

    def test_executive_snapshot_regression(self):
        snap = self.engine.executive_snapshot()
        self.assertEqual(snap["latest_month"], "2025-12-01")
        self.assertAlmostEqual(snap["total_revenue"], 75202254.89, places=2)
        self.assertAlmostEqual(snap["revenue_mom_pct"], -0.23, places=2)


if __name__ == "__main__":
    unittest.main()
