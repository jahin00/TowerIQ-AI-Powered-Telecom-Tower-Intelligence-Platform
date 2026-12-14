"""Data grain / DQ regression tests — stdlib only (csv + sqlite3)."""
import csv
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(rel):
    with open(ROOT / rel, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class TestGrainAndQuality(unittest.TestCase):
    def test_clean_grain_500x24(self):
        rows = read_csv("data/processed/tower_monthly_clean.csv")
        self.assertEqual(len(rows), 12000)
        keys = {(r["tower_id"], r["month"]) for r in rows}
        self.assertEqual(len(keys), 12000)  # one row per tower-month
        self.assertEqual(len({r["tower_id"] for r in rows}), 500)
        self.assertEqual(len({r["month"] for r in rows}), 24)
        for col in ("revenue", "active_tenants", "downtime_hours"):
            self.assertTrue(all(r[col] != "" for r in rows), col)

    def test_raw_messy_shape(self):
        rows = read_csv("data/raw/tower_operations_messy.csv")
        self.assertEqual(len(rows), 12120)
        keys = [(r["tower_id"], r["month"]) for r in rows]
        self.assertEqual(len(keys) - len(set(keys)), 120)  # duplicates

    def test_database_counts(self):
        conn = sqlite3.connect(
            f"file:{ROOT / 'database' / 'toweriq.db'}?mode=ro", uri=True)
        try:
            counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}")
                      .fetchone()[0]
                      for t in ("regions", "towers", "tower_operations_raw",
                                "tower_data_quality", "tower_monthly_clean")}
        finally:
            conn.close()
        self.assertEqual(counts, {"regions": 8, "towers": 500,
                                  "tower_operations_raw": 12120,
                                  "tower_data_quality": 12120,
                                  "tower_monthly_clean": 12000})

    def test_latest_month_regression(self):
        rows = [r for r in read_csv("data/processed/tower_monthly_clean.csv")
                if r["month"] == "2025-12-01"]
        self.assertEqual(len(rows), 500)
        self.assertAlmostEqual(sum(float(r["revenue"]) for r in rows),
                               75202254.89, places=2)
        self.assertEqual(sum(int(r["active_tenants"]) for r in rows), 2435)
        self.assertEqual(sum(int(r["available_slots"]) for r in rows), 3370)


if __name__ == "__main__":
    unittest.main()
