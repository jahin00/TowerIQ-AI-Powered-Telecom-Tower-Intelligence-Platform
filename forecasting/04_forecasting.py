"""Revenue forecasting with time-based holdout (completed 2026-12-14).

The shipped version of this file was a stub that only printed the row
count; the forecasting outputs existed without runnable code. This version
implements the documented methodology (FORECASTING_METHODOLOGY.md):
final 4 months held out, Naive / 3M moving average / Holt trend /
seasonal ARIMA(1,1,1)x(1,0,1,12) compared on network revenue, then the
10 highest-revenue towers evaluated individually and forecast 4 months.

Outputs go to forecasting/reproduced/ by default; shipped files remain
canonical until a rerun is reviewed. Pass --write-canonical to replace.
Honest headline from shipped holdout: ARIMA MAPE 0.238% vs Naive 0.239% —
a near-tie; ARIMA barely beats the naive baseline on this synthetic series.
"""
from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
HOLDOUT = 4
HORIZON = 4


def metrics(actual: np.ndarray, pred: np.ndarray) -> dict:
    err = actual - pred
    return {"MAE": float(np.mean(np.abs(err))),
            "RMSE": float(np.sqrt(np.mean(err ** 2))),
            "MAPE_pct": float(np.mean(np.abs(err / actual)) * 100)}


def forecast_all(train: pd.Series, steps: int) -> dict[str, np.ndarray]:
    out = {}
    out["Naive"] = np.repeat(train.iloc[-1], steps)
    out["3M_Moving_Average"] = np.repeat(train.iloc[-3:].mean(), steps)
    out["Holt_Trend"] = np.asarray(
        ExponentialSmoothing(train, trend="add").fit().forecast(steps))
    out["ARIMA"] = np.asarray(
        ARIMA(train, order=(1, 1, 1),
              seasonal_order=(1, 0, 1, 12)).fit().forecast(steps))
    return out


def evaluate(series: pd.Series) -> tuple[pd.DataFrame, dict]:
    train, test = series.iloc[:-HOLDOUT], series.iloc[-HOLDOUT:]
    preds = forecast_all(train, HOLDOUT)
    rows = [{"model": name, **metrics(test.values, pred)}
            for name, pred in preds.items()]
    comparison = pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)
    return comparison, preds


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write-canonical", action="store_true")
    args = ap.parse_args()
    out = ROOT / "forecasting" if args.write_canonical \
        else ROOT / "forecasting" / "reproduced"
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(ROOT / "data/processed/tower_monthly_clean.csv",
                     parse_dates=["month"])
    network = df.groupby("month").revenue.sum().sort_index()
    comparison, preds = evaluate(network)
    comparison.to_csv(out / "network_model_comparison.csv", index=False)

    holdout = pd.DataFrame({"month": network.index[-HOLDOUT:].strftime("%Y-%m-%d"),
                            "actual_revenue": network.values[-HOLDOUT:]})
    for name, pred in preds.items():
        holdout[name] = pred
    holdout.to_csv(out / "network_holdout_predictions.csv", index=False)

    best = comparison.iloc[0].model
    future_months = pd.date_range(network.index[-1] + pd.offsets.MonthBegin(1),
                                  periods=HORIZON, freq="MS")
    future = forecast_all(network, HORIZON)[best]
    pd.DataFrame({"month": future_months.strftime("%Y-%m-%d"),
                  "forecast_revenue": future, "model": best}
                 ).to_csv(out / "network_future_forecast.csv", index=False)

    # Shipped selection = top 10 towers by latest-month revenue.
    latest = df[df.month == df.month.max()]
    top_towers = (latest.sort_values("revenue", ascending=False)
                        .head(10).tower_id.tolist())
    tower_rows, tower_future = [], []
    for tower in top_towers:
        series = (df[df.tower_id == tower].set_index("month")
                    .revenue.sort_index())
        comp, _ = evaluate(series)
        # Shipped tower comparison covers Naive/Holt/ARIMA only.
        comp = comp[comp.model != "3M_Moving_Average"].reset_index(drop=True)
        comp["tower_id"] = tower
        tower_rows.append(comp)
        tower_best = comp.iloc[0].model
        tower_future.append(pd.DataFrame({
            "tower_id": tower,
            "month": future_months.strftime("%Y-%m-%d"),
            "forecast_revenue": forecast_all(series, HORIZON)[tower_best],
            "selected_model": tower_best}))
    pd.concat(tower_rows).to_csv(out / "tower_model_comparison.csv",
                                 index=False)
    pd.concat(tower_future).to_csv(out / "tower_future_forecasts.csv",
                                   index=False)

    summary = {"network_test_months": HOLDOUT, "network_best_model": best,
               "network_model_comparison": comparison.to_dict("records"),
               "selected_towers": top_towers,
               "future_horizon_months": HORIZON}
    (out / "forecasting_summary.json").write_text(json.dumps(summary, indent=2))
    print(comparison.to_string(index=False))
    print(f"best={best} towers={top_towers} -> {out}")


if __name__ == "__main__":
    main()
