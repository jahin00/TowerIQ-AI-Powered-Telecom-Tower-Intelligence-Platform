# TowerIQ Power BI build guide (Jahin, Desktop)
Pack: corrected CSVs + measures.dax + theme. DAX is UNVERIFIED in Desktop —
verify each card against EXPECTED_VALUES.md; send Muse any error text.

## 1. Load (10 min)
Get Data → Text/CSV, load all 7 files in powerbi/data/:
DimDate, DimTower, DimTowerRisk, FactTowerMonthly, FactNetworkForecast,
FactTowerForecast, DataQualitySummary.
Set types: date_key/risk_as_of_month = Date; revenue/costs/forecast = Decimal;
active_tenants/available_slots/incidents = Whole Number; scores = Decimal.
Options → Data load → turn OFF Auto date/time. Close & Apply.

## 2. Relationships (Model view, all single-direction dim → fact)
- DimTower[tower_id] 1:* FactTowerMonthly[tower_id]
- DimDate[date_key] 1:* FactTowerMonthly[date_key]
- DimTower[tower_id] 1:* DimTowerRisk[tower_id]  (1:1 also fine; keep single direction DimTower → DimTowerRisk)
- DimDate[date_key] 1:* FactNetworkForecast[date_key]
- DimTower[tower_id] 1:* FactTowerForecast[tower_id]
- DimDate[date_key] 1:* FactTowerForecast[date_key]
No DimRegion (region is on DimTower). No bidirectional, no fact-to-fact.
Mark DimDate as date table (date_key). Sort month_name by month_number,
year_month by month_sort. Hide key columns (tower_month_key, region_id).

## 3. Measures (15 min)
Create _Measures: Home → Enter data → one column "x", load, delete column
later or leave hidden. Paste each measure from powerbi/measures.dax one by
one (New measure), set display folder + format from the comment above it,
hide Anchor Month + Previous Month/Year helpers.

## 4. Theme
View → Themes → Browse → powerbi/toweriq-theme.json.

## 5. Pages (16:9)
1. **Executive Overview** — cards: Total Revenue, Revenue MoM %,
   Capacity Utilisation %, Tenants per Tower, At Risk Towers, Critical
   Towers. Charts: monthly revenue line, revenue by region bar,
   utilisation by region, downtime by region, risk band count (DimTowerRisk).
   Slicers: year_month, region_name, tower_type. Footer text:
   "Synthetic data · 500 towers · Jan 2024–Dec 2025 · risk as of Dec 2025".
2. **Regional Intelligence** — revenue trend, Revenue per Tenant (EoP),
   utilisation, downtime, incidents by region; tower table filtered by region.
3. **Tower Risk** — table from DimTowerRisk + DimTower (tower, region, type,
   latest score/band, latest revenue change); conditional formatting on band.
   Drillthrough page **Tower Detail** (tower_id): monthly revenue/tenants/
   downtime lines + anomaly markers table.
4. **Forecast** — actual monthly revenue vs Forecast Revenue (note: forecast
   is Jan–Apr 2026, ARIMA; state honest near-tie vs naive in a text box),
   tower forecast table (10 towers).
5. **Data Quality** — table visual from DataQualitySummary + text box:
   raw → flagged → clean flow, synthetic provenance, limitations.

Alt text on every visual (Format → General → Alt text). Titles descriptive.

## 6. Verify, then save
Check every EXPECTED_VALUES.md row incl. the three sanity traps.
File → Save as → Power BI Project (.pbip) into the repo powerbi/ folder;
also save .pbix. Screenshots: each page full-window (5 + Tower Detail),
Model view. Send Muse screenshots + any DAX errors.
