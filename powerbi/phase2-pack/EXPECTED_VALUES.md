# Expected values — verify every card against these
Computed by Muse from the corrected CSVs in this pack. If a card disagrees,
the measure/relationship is wrong — do not adjust the expected value.

## No slicers / all months selected
| Measure | Expected |
|---|---|
| Total Revenue (24 months) | 1,816,204,792.32 |
| Active Tenants (EoP) | 2,435 (Dec 2025 anchor — NOT 24× that) |
| Available Slots (EoP) | 3,370 |
| Tower Count (EoP) | 500 |
| Capacity Utilisation % | 72.26% |
| Tenants per Tower | 4.87 |
| At Risk Towers | 7 |
| Critical Towers | 1 |
| Anomaly Tower-Months | 360 |
| Forecast Revenue (2026-01..04) | 301,340,419.26 |

## Slicer: Dec 2025 only (2025-12)
| Measure | Expected |
|---|---|
| Total Revenue | 75,202,254.89 |
| Revenue MoM % | −0.23% (Nov 2025: 75,378,126.90) |
| Revenue YoY % | −1.12% (Dec 2024: 76,055,513.14) |
| Revenue per Tenant (EoP) | 30,883.88 |
| Operating Margin % | 85.83% |
| Average Downtime Hours | 3.84 |
| Total Incidents | 596 |
| Anomaly Tower-Months | 30 |

## Risk snapshot (DimTowerRisk, as of Dec 2025)
Healthy 383 · Watch 110 · At Risk 6 · Critical 1 (total 500)

## Data Quality page
Raw 12,120 · duplicates removed 120 · quality-flagged 496 · clean 12,000 ·
nulls after cleaning 0 · anomalies 360 · At Risk/Critical towers 7

## Sanity traps
- Select full year 2025: Active Tenants (EoP) must still read 2,435.
- Revenue MoM % with multiple months selected must be blank (guard).
- Forecast page months Jan–Apr 2026 must show values, not (Blank) date.
