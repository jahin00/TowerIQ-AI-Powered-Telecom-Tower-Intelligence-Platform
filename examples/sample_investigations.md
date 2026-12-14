# Sample TowerIQ investigations

## 1. Tower investigation
Question: `Why did tower T0148 decline?`

The engine extracts the tower's latest KPI row and 24-month history. The LLM receives only this evidence and must distinguish observed decline from possible causes.

Expected structure:
- Observed revenue change
- Tenant change
- Downtime change
- Other relevant operating metrics
- What the data does **not** prove
- Next investigation step

## 2. Declining tower screen
Question: `Which towers are declining?`

Returns the 10 lowest revenue-change observations from the KPI view.

## 3. Regional performance
Question: `How are the regions performing?`

Returns revenue, average tenancy, downtime and incidents by region.

## 4. Data quality
Question: `What is the current data quality status?`

Returns raw row count, quality-flagged row count and clean analytical row count.
