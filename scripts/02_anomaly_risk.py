"""Isolation Forest anomaly screening + transparent latest-month risk score.

Rebuilt 2026-12-14 because the original script was not shipped. It does NOT
reproduce the shipped analysis/ anomaly labels exactly (different seed /
library version / unknown original settings): with the documented features
below, contamination=0.03 and seed 42 it flags the same COUNT (360 of
12,000) and agrees with shipped labels on ~98.8% of rows. For that reason
outputs go to analysis/reproduced/ by default and the shipped files remain
canonical; pass --write-canonical to replace them with this rerun.

Risk score (project-defined screening heuristic, not an industry standard),
latest month only:
    score = clip(1.15 * min(revenue decline %, 50)
                 + 17 * min(tenant decline, 2)
                 + 3.5 * max(downtime - tower median downtime, 0)
                 + 11 * (latest month flagged anomalous), 0, 100)
    bands: <30 Healthy, 30-60 Watch, 60-80 At Risk, >=80 Critical
Weights were fitted to approximate the shipped score distribution; shipped
bands were Healthy 383 / Watch 110 / At Risk 6 / Critical 1.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["revenue", "tenancy_rate", "downtime_hours", "incidents",
            "operating_cost", "revenue_per_tenant"]


def run(out_dir: Path, seed: int = 42) -> dict:
    clean = pd.read_csv(ROOT / "data/processed/tower_monthly_clean.csv",
                        parse_dates=["month"])
    kpi = pd.read_csv(ROOT / "data/processed/tower_monthly_kpi.csv",
                      parse_dates=["month"])

    model = IsolationForest(contamination=0.03, random_state=seed,
                            n_estimators=200)
    labels = model.fit_predict(clean[FEATURES])
    # decision_function: higher = more normal; shipped anomaly_score is
    # positive for anomalies, so store the negated value.
    scores = -model.decision_function(clean[FEATURES])
    anomalies = pd.DataFrame({
        "tower_id": clean.tower_id,
        "month": clean.month.dt.strftime("%Y-%m-%d"),
        "anomaly_label": np.where(labels == -1, "Anomaly", "Normal"),
        "anomaly_score": scores,
    }).sort_values("anomaly_score", ascending=False)

    summary = (anomalies.assign(is_anom=anomalies.anomaly_label == "Anomaly")
               .groupby("tower_id")
               .agg(anomaly_months=("is_anom", "sum"),
                    max_anomaly_score=("anomaly_score", "max"))
               .reset_index()
               .sort_values(["anomaly_months", "max_anomaly_score"],
                            ascending=False))

    latest_month = kpi.month.max()
    latest = kpi[kpi.month == latest_month].copy()
    median_dt = kpi.groupby("tower_id").downtime_hours.median()
    latest["median_downtime"] = latest.tower_id.map(median_dt)
    latest = latest.merge(
        anomalies.assign(month=pd.to_datetime(anomalies.month)),
        on=["tower_id", "month"], how="left")
    rev_dec = (-latest.revenue_change_pct).clip(0, 50).fillna(0)
    ten_dec = (-latest.tenant_change).clip(0, 2).fillna(0)
    dt_excess = (latest.downtime_hours - latest.median_downtime).clip(0)
    is_anom = (latest.anomaly_label == "Anomaly").astype(float)
    latest["risk_score"] = (1.15 * rev_dec + 17 * ten_dec
                            + 3.5 * dt_excess + 11 * is_anom).clip(0, 100).round(1)
    latest["risk_band"] = pd.cut(
        latest.risk_score, [-0.1, 30, 60, 80, 100.1],
        labels=["Healthy", "Watch", "At Risk", "Critical"]).astype(str)
    risk = (latest[["tower_id", "region_name", "tower_type", "month",
                    "revenue", "revenue_change_pct", "active_tenants",
                    "tenant_change", "tenancy_rate", "downtime_hours",
                    "incidents", "risk_score", "risk_band", "anomaly_label"]]
            .sort_values("risk_score", ascending=False))
    risk["month"] = risk.month.dt.strftime("%Y-%m-%d")

    out_dir.mkdir(parents=True, exist_ok=True)
    anomalies.to_csv(out_dir / "row_level_anomalies.csv", index=False)
    summary.to_csv(out_dir / "tower_anomaly_summary.csv", index=False)
    risk.to_csv(out_dir / "tower_risk_latest.csv", index=False)
    return {
        "anomalies": int((anomalies.anomaly_label == "Anomaly").sum()),
        "bands": risk.risk_band.value_counts().to_dict(),
        "top_risk": risk.iloc[0].tower_id,
        "top_score": float(risk.iloc[0].risk_score),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--write-canonical", action="store_true",
                    help="overwrite shipped analysis/ outputs (default: "
                         "write to analysis/reproduced/)")
    args = ap.parse_args()
    out = ROOT / "analysis" if args.write_canonical \
        else ROOT / "analysis" / "reproduced"
    result = run(out, seed=args.seed)
    print(f"anomalies={result['anomalies']} bands={result['bands']} "
          f"top={result['top_risk']} score={result['top_score']} -> {out}")


if __name__ == "__main__":
    main()
