# What changed vs shipped powerbi/data (Phase 2)
1. **DimDate**: 24 → 28 rows, extended 2026-01..2026-04 so forecast rows are
   no longer orphans. Added quarter_number, month_short, month_start/end,
   month_sort, is_forecast_month. Month grain (date_key = first of month).
2. **DimTower**: region_name flattened in (already present), duplicate
   tower_key dropped. **DimRegion removed** — star schema, region lives on
   DimTower; no snowflake chain.
3. **FactTowerMonthly risk/anomaly FIXED**: shipped file broadcast each
   tower's Dec-2025 risk_score/risk_band/anomaly_label across all 24 months
   (720 "Anomaly" rows). Now: row-level anomaly_label + anomaly_score per
   tower-month from analysis/row_level_anomalies.csv (360 anomalies, 3.0%);
   risk moved to **DimTowerRisk** (one row per tower, latest_risk_score/band,
   risk_as_of_month = 2025-12-01) — a labelled snapshot, never broadcast.
4. Fact derived columns dropped (tenancy_rate, revenue_per_tenant,
   estimated_operating_margin): they are measures now, so definitions live
   in one place. Region columns dropped from fact (via DimTower).
5. Forecast facts: month renamed date_key so DimDate relationships are clean;
   FactTowerForecast now gets both tower and date relationships.
6. **DataQualitySummary.csv added** for the Data Quality page.
7. Measures rewritten (measures.dax): EoP anchoring, Capacity Utilisation %
   rename, risk via DimTowerRisk (never MAX(text)), MoM/YoY single-month
   guards. Risk band thresholds inferred from shipped data: Healthy <30,
   Watch 30–<60, At Risk 60–<80, Critical ≥80 (gaps in data fit exactly).
Validation (Muse, python): grain 12,000 distinct tower-months; 0 orphans
fact/forecast/risk vs dims; DimDate covers all forecast dates.
