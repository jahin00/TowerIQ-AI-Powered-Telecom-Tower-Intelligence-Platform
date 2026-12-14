# Reproducibility record (Phase 1, 2026-12-14)

Original upload was missing the data-generation, EDA and anomaly/risk
scripts, `forecasting/04_forecasting.py` was a stub, and
`requirements.txt` listed only streamlit. This record states what was
rebuilt and exactly how reruns compare with shipped outputs. Rerun
environment: Python 3.12, pandas 3.1.2, scikit-learn 1.10.0,
statsmodels 0.15.0, streamlit 1.68.0 (workspace venv, deleted after use).

## Reproduces exactly (deterministic)
- `scripts/01_eda.py` → descriptive statistics, correlations, monthly
  trend, regional performance: **identical** to shipped values
  (max abs diff 0.0; correlations 2.2e-16 float noise).
  Regression: 12,000 rows, 500 towers, 24 months,
  total revenue 1,816,204,792.32, mean tenancy rate 0.7287,
  mean downtime 3.6282h.
- `forecasting/04_forecasting.py` (completed from stub) → network holdout
  comparison and future forecast **identical** to shipped
  (ARIMA MAE 178,849.93 / RMSE 229,223.86 / MAPE 0.238%;
  Naive MAPE 0.239% — near-tie). Tower-level (top 10 by latest-month
  revenue, Naive/Holt/ARIMA): same towers, same selected models,
  MAE within 14.1 and forecast within 491 (statsmodels version noise).
  Outputs written to `forecasting/reproduced/`; shipped files unchanged.
- Engine + DQ tests: `python -m unittest discover -s tests` → 7 tests OK
  (read-only SQL guard, decliners, quality counts 12,120/496/12,000,
  grain 500×24, latest-month revenue 75,202,254.89, tenants 2,435,
  slots 3,370). Streamlit app passes headless AppTest, no exceptions.

## Reproduces approximately (documented, shipped files kept canonical)
- `scripts/02_anomaly_risk.py` Isolation Forest (features: revenue,
  tenancy_rate, downtime_hours, incidents, operating_cost,
  revenue_per_tenant; contamination 0.03; seed 42; 200 trees):
  flags **360** anomalies like shipped, agrees with shipped labels on
  **98.78%** of rows (287 of 360 overlap). Original seed/settings/library
  version unknown, so exact label reproduction is not claimed.
- Risk score: original formula was not shipped. Rebuilt transparent
  formula (see script docstring) gives bands Healthy 391 / Watch 97 /
  At Risk 11 / Critical 1 vs shipped 383 / 110 / 6 / 1, top tower T0348
  (86.3) vs shipped T0148 (80.3). Outputs in `analysis/reproduced/`;
  shipped `analysis/` and Power BI fact risk columns unchanged.
- Known shipped inconsistency: `FactTowerMonthly.csv` anomaly_label is a
  per-tower latest flag broadcast across all 24 months (30 towers × 24 =
  720 "Anomaly" rows), while `analysis/row_level_anomalies.csv` is
  row-level (360). Likewise fact risk_score/band is the latest-month
  score repeated every month. Fix belongs to the Power BI phase.

## Equivalent, not identical
- `scripts/00_generate_synthetic_data.py` (seed 42) regenerates a fresh
  synthetic dataset with the same schema/grain and similar distributions
  (mean revenue 146,111 vs shipped 151,350; mean tenancy rate 0.715 vs
  0.729; mean downtime 3.70 vs 3.63). It does **not** recreate the
  shipped rows; the original generator and seed are lost. Output goes to
  `data/generated/` (not shipped in the zip) and never overwrites data.

## Cleanup applied
- Removed `__pycache__/`, `.pytest_cache/`, duplicate `app/toweriq.db`
  and the 0-byte root `toweriq.db`; the single database is
  `database/toweriq.db`. App/engine/report paths fixed to point there
  (previously `app.py` pointed at the 0-byte root file).
- `requirements.txt` completed: pandas, numpy, scipy, scikit-learn,
  statsmodels, streamlit.
- README: clone/venv commands fixed, provenance/limitations and the
  ARIMA-vs-naive near-tie stated up front, Power BI limitation explicit.

## Not tested
- Power BI Desktop build and DAX (Phase 2, needs Jahin's Desktop).
- Live LLM endpoint (evidence-only mode tested via AppTest only).
- Windows double-click / local run on Jahin's laptop.
