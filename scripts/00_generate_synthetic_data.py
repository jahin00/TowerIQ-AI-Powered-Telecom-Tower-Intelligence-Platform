"""Regenerate an EQUIVALENT synthetic TowerIQ dataset (seeded).

The original generator was not shipped with the project, so this script does
NOT reproduce the shipped CSVs byte-for-byte and must not be described as
doing so. It produces a fresh synthetic dataset with the same schema, grain
(500 towers x 24 months = 12,000 tower-months), regions, tower types/slots
and approximately the same distributions as the shipped clean data
(calibrated 2026-12-14: mean revenue ~151k, mean tenancy rate ~0.73,
mean downtime ~3.63h, mean incidents ~1.14).

Output goes to data/generated/ by default so shipped data is never
overwritten. All data is synthetic; no real tower/operator data is used.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REGIONS = [
    ("R01", "Dhaka", 23.81, 90.41), ("R02", "Chattogram", 22.36, 91.78),
    ("R03", "Sylhet", 24.90, 91.87), ("R04", "Rajshahi", 24.37, 88.60),
    ("R05", "Khulna", 22.85, 89.54), ("R06", "Barishal", 22.70, 90.35),
    ("R07", "Rangpur", 25.74, 89.24), ("R08", "Mymensingh", 24.75, 90.40),
]
TYPES = [("Macro", 8, 0.542), ("Rooftop", 6, 0.286), ("Small Cell", 4, 0.172)]


def generate(seed: int = 42, n_towers: int = 500, months: int = 24):
    rng = np.random.default_rng(seed)
    region_idx = np.array([i % len(REGIONS) for i in range(n_towers)])
    rng.shuffle(region_idx)
    type_idx = rng.choice(len(TYPES), size=n_towers,
                           p=[t[2] for t in TYPES])
    towers = pd.DataFrame({
        "tower_id": [f"T{i + 1:04d}" for i in range(n_towers)],
        "region_id": [REGIONS[i][0] for i in region_idx],
        "tower_type": [TYPES[i][0] for i in type_idx],
        "latitude": [round(REGIONS[r][2] + rng.normal(0, 0.35), 6)
                     for r in region_idx],
        "longitude": [round(REGIONS[r][3] + rng.normal(0, 0.35), 6)
                      for r in region_idx],
        "installation_year": rng.integers(2010, 2024, n_towers),
        "available_slots": [TYPES[i][1] for i in type_idx],
    })
    regions = pd.DataFrame([(r[0], r[1]) for r in REGIONS],
                           columns=["region_id", "region_name"])
    month_index = pd.date_range("2024-01-01", periods=months, freq="MS")

    # Per-tower latent quality: a small share of towers decline over time.
    base_occupancy = rng.beta(7.3, 2.7, n_towers)          # mean ~0.73
    declining = rng.random(n_towers) < 0.06
    rent_level = rng.lognormal(mean=np.log(30000), sigma=0.22, size=n_towers)

    rows = []
    for ti, tower in towers.iterrows():
        slots = int(tower.available_slots)
        for mi, month in enumerate(month_index):
            occ = base_occupancy[ti] + rng.normal(0, 0.07)
            if declining[ti]:
                occ -= 0.012 * mi
            tenants = int(np.clip(round(occ * slots), 1, slots))
            downtime = float(np.clip(rng.gamma(5.6, 0.65)
                                     + (2.5 if declining[ti] and mi > 15 else 0),
                                     0.2, 14.5))
            incidents = int(rng.poisson(0.55 + downtime / 6))
            revenue = tenants * rent_level[ti] * rng.lognormal(0, 0.10)
            operating = float(np.clip(rng.normal(21130, 3940), 6800, 40000))
            maintenance = float(np.clip(rng.normal(12130, 3020)
                                        + incidents * 350, 3000, 30500))
            rows.append({
                "tower_id": tower.tower_id, "region_id": tower.region_id,
                "region_name": REGIONS[region_idx[ti]][1],
                "tower_type": tower.tower_type,
                "month": month.strftime("%Y-%m-%d"),
                "revenue": round(revenue, 2),
                "operating_cost": round(operating, 2),
                "active_tenants": tenants, "available_slots": slots,
                "downtime_hours": round(downtime, 2), "incidents": incidents,
                "maintenance_cost": round(maintenance, 2),
            })
    clean = pd.DataFrame(rows)
    clean["tenancy_rate"] = (clean.active_tenants
                             / clean.available_slots).round(4)
    clean["revenue_per_tenant"] = (clean.revenue
                                   / clean.active_tenants).round(2)
    clean["estimated_operating_margin"] = (clean.revenue
                                           - clean.operating_cost).round(2)

    # Messy copy: duplicates + nulls, mirroring shipped raw shape
    # (12,120 rows, ~496 flagged in shipped data; counts here are seeded).
    messy = clean.drop(columns=["tenancy_rate", "revenue_per_tenant",
                                "estimated_operating_margin"]).copy()
    messy["month_raw"] = messy["month"]
    dup = messy.sample(120, random_state=seed)
    messy = pd.concat([messy, dup], ignore_index=True)
    for col, n in [("revenue", 72), ("active_tenants", 96),
                   ("downtime_hours", 61)]:
        idx = rng.choice(messy.index, size=n, replace=False)
        messy.loc[idx, col] = np.nan
    messy = messy.sample(frac=1, random_state=seed).reset_index(drop=True)
    return regions, towers, clean, messy


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "generated")
    args = ap.parse_args()
    regions, towers, clean, messy = generate(seed=args.seed)
    args.out.mkdir(parents=True, exist_ok=True)
    regions.to_csv(args.out / "regions.csv", index=False)
    towers.to_csv(args.out / "towers.csv", index=False)
    clean.to_csv(args.out / "tower_monthly_clean.csv", index=False)
    messy.to_csv(args.out / "tower_operations_messy.csv", index=False)
    print(f"seed={args.seed} towers={len(towers)} clean_rows={len(clean)} "
          f"messy_rows={len(messy)} mean_revenue={clean.revenue.mean():,.2f} "
          f"mean_tenancy_rate={clean.tenancy_rate.mean():.4f} "
          f"mean_downtime={clean.downtime_hours.mean():.2f} -> {args.out}")


if __name__ == "__main__":
    main()
