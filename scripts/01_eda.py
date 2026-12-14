"""EDA over the shipped clean tower-month data.

Regenerates descriptive_statistics.csv, correlation_analysis.csv,
monthly_business_trend.csv and regional_performance.csv in analysis/.
These are deterministic functions of data/processed/tower_monthly_clean.csv
and reproduce the shipped values (see docs/REPRODUCIBILITY.md).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "processed" / "tower_monthly_clean.csv"
OUT = ROOT / "analysis"

DESC_COLS = ["revenue", "operating_cost", "active_tenants", "available_slots",
             "tenancy_rate", "downtime_hours", "incidents",
             "maintenance_cost", "revenue_per_tenant",
             "estimated_operating_margin"]
CORR_PAIRS = [("revenue", "tenancy_rate"), ("revenue", "downtime_hours"),
              ("revenue", "incidents"), ("revenue", "operating_cost"),
              ("revenue", "active_tenants")]


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["month"])
    OUT.mkdir(exist_ok=True)

    desc = df[DESC_COLS].describe().T
    desc["cv"] = desc["std"] / desc["mean"]
    desc.to_csv(OUT / "descriptive_statistics.csv")

    corr_rows = []
    for x, y in CORR_PAIRS:
        pr, pp = stats.pearsonr(df[x], df[y])
        sr, sp = stats.spearmanr(df[x], df[y])
        corr_rows.append({"metric_x": x, "metric_y": y, "pearson_r": pr,
                          "pearson_p": pp, "spearman_rho": sr,
                          "spearman_p": sp, "n": len(df)})
    pd.DataFrame(corr_rows).to_csv(OUT / "correlation_analysis.csv",
                                   index=False)

    trend = (df.groupby("month")
               .agg(total_revenue=("revenue", "sum"),
                    avg_tenancy_rate=("tenancy_rate", "mean"),
                    avg_downtime_hours=("downtime_hours", "mean"),
                    active_tenants=("active_tenants", "sum"),
                    operating_cost=("operating_cost", "sum"))
               .reset_index())
    trend["revenue_mom_pct"] = trend.total_revenue.pct_change() * 100
    trend.to_csv(OUT / "monthly_business_trend.csv", index=False)

    regional = (df.groupby("region_name")
                  .agg(total_revenue=("revenue", "sum"),
                       avg_monthly_revenue=("revenue", "mean"),
                       avg_tenancy_rate=("tenancy_rate", "mean"),
                       avg_downtime_hours=("downtime_hours", "mean"),
                       avg_revenue_per_tenant=("revenue_per_tenant", "mean"),
                       tower_count=("tower_id", "nunique"),
                       avg_operating_margin=("estimated_operating_margin",
                                             "mean"))
                  .reset_index())
    regional["avg_tenancy_pct"] = regional.avg_tenancy_rate * 100
    regional = regional.sort_values("total_revenue", ascending=False)
    regional.to_csv(OUT / "regional_performance.csv", index=False)

    print(f"rows={len(df)} towers={df.tower_id.nunique()} "
          f"months={df.month.nunique()} "
          f"total_revenue={df.revenue.sum():,.2f} "
          f"mean_tenancy_rate={df.tenancy_rate.mean():.4f} "
          f"mean_downtime={df.downtime_hours.mean():.4f}")


if __name__ == "__main__":
    main()
