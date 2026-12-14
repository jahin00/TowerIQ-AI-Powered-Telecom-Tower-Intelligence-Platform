# TowerIQ: Telecom Tower Intelligence Platform

TowerIQ is an end-to-end telecom analytics portfolio project that turns messy
tower operations data into operational KPIs, anomaly/risk signals, revenue
forecasts, a Power BI semantic-model design, and evidence-grounded
natural-language investigations.

## Data provenance and limitations — read first

- **The dataset is synthetic.** 500 towers × 24 months (2024-01 to 2025-12)
  = 12,000 clean tower-months across 8 Bangladeshi regions; the raw messy
  file has 12,120 rows (120 duplicate tower-months, injected nulls), of
  which 496 rows are quality-flagged in the SQL audit layer. No real
  tower, operator, or contract data is used, and there is no operator or
  contract dimension in this project.
- `tenancy_rate` here is **capacity utilisation** (active tenants ÷
  available slots, slots 4/6/8 by tower type), not the towerco tenancy
  ratio (tenants per tower; 4.87 in the latest synthetic month). Do not
  quote it as an industry tenancy ratio.
- Risk bands, anomaly flags and revenue-at-risk thresholds are
  **project-defined screening heuristics**, not telecom-industry standards.
- Forecasting headline, honestly: on the 4-month holdout, seasonal ARIMA
  MAPE is 0.238% vs the naive last-value baseline at 0.239% — **a near-tie**.
  ARIMA barely beats naive on this smooth synthetic series; Holt trend is
  worst (1.11%). The value is the validated comparison, not a forecasting
  breakthrough.
- Power BI: `powerbi/` contains the star-schema CSVs, build order, report
  specification and DAX measure file. **No `.pbix` is included**; the file
  must be built in Power BI Desktop following `powerbi/BUILD_ORDER.md`,
  and the DAX has not been verified in Desktop yet.
- Reproducibility status per component: see `docs/REPRODUCIBILITY.md`.

## Demonstrates
- Data-quality inspection and auditability (raw / flagged / clean layers)
- SQL cleaning and analytical views (SQLite)
- EDA, descriptive statistics and correlation analysis
- Isolation Forest anomaly screening and transparent tower risk scoring
- Time-series revenue forecasting with time-based holdout validation
- Power BI star-schema design and DAX (design + spec; see limitation above)
- Read-only natural-language investigation console (Streamlit)
- Evidence-grounded optional LLM reporting with analytical guardrails

## Run

```bash
git clone https://github.com/jahin00/TowerIQ-AI-Powered-Telecom-Tower-Intelligence-Platform.git
cd TowerIQ-AI-Powered-Telecom-Tower-Intelligence-Platform
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Windows (cmd)
.venv\Scripts\activate.bat
# macOS / Linux
source .venv/bin/activate
```

Then install and run:

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

Tests (stdlib unittest, no pytest needed):

```bash
python -m unittest discover -s tests -v
```

Reproduce the analysis (see `docs/REPRODUCIBILITY.md` for what matches):

```bash
python scripts/01_eda.py
python scripts/02_anomaly_risk.py
python forecasting/04_forecasting.py
python scripts/00_generate_synthetic_data.py   # equivalent synthetic data
```

The investigation console works in evidence-only mode without an LLM key.
An API-compatible endpoint can be configured through environment variables
(see `.env.example`).

## Example questions
- Why did tower T0148 decline?
- Which towers are declining?
- How are the regions performing?
- What is the current data quality status?

## Guardrails
1. Only SELECT/WITH read-only SQL is accepted.
2. Mutating SQL and multiple statements are blocked.
3. Query output is capped.
4. Evidence is retrieved before explanation.
5. Temporal association is not presented as causal proof.
6. Project-defined thresholds are documented as assumptions.

## Structure
`data/` raw and processed data | `database/` SQL and SQLite DB |
`scripts/` generation, EDA, anomaly/risk | `analysis/` statistics and risk |
`forecasting/` models | `powerbi/` semantic/report assets |
`app/` investigation layer | `prompts/` grounding |
`docs/` architecture, demo, reproducibility | `tests/` unittest suite
