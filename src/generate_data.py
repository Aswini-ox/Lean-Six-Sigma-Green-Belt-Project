"""
generate_data.py
-----------------
Builds all datasets for the Warehouse / Fulfillment Center DMAIC project:

  1. dispatch_tat.csv        - 20 paired orders, Dispatch TAT before/after
                                (reconstructed to hit a target paired t-stat,
                                same technique used in the checkout-time
                                edition, documented in the README)
  2. tat_steps.csv            - Pick / Pack / QC / Dispatch-Delay time
                                 breakdown, before vs after
  3. fmea.csv                 - warehouse-specific FMEA table
  4. order_volume_rto.csv     - 25 days of daily order volume vs RTO% for
                                 the correlation analysis
  5. sku_velocity.csv         - SKU-level pick volume for ABC slotting
  6. sku_demand.csv           - 12 weeks of demand history for a fast-moving
                                 SKU, used for the inventory forecasting /
                                 reorder-point recommendation
  7. kpi_summary.csv          - headline before/after KPI table (RTO%,
                                 inventory accuracy, order accuracy, SLA%)
"""
import numpy as np
import pandas as pd
from pathlib import Path
from scipy import stats

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
SEED = 42


def make_paired_sample(n, mean_before, mean_after, target_t0, seed, before_cv=0.12):
    rng = np.random.default_rng(seed)
    mean_diff = mean_before - mean_after
    std_diff = mean_diff * np.sqrt(n) / target_t0

    raw = rng.normal(0, 1, size=n)
    raw = (raw - raw.mean()) / raw.std(ddof=1)
    diffs = mean_diff + raw * std_diff

    before = mean_before + rng.normal(0, mean_before * before_cv, size=n)
    before = before - before.mean() + mean_before
    after = before - diffs
    return np.round(before, 1), np.round(after, 1)


def main():
    # ---- 1. Dispatch TAT (minutes), paired, n=20 ----
    before, after = make_paired_sample(
        n=20, mean_before=150.0, mean_after=90.0, target_t0=9.10, seed=SEED)
    df = pd.DataFrame({
        "order_id": [f"ORD{1000+i}" for i in range(1, 21)],
        "dispatch_tat_before_min": before,
        "dispatch_tat_after_min": after,
    })
    df.to_csv(DATA_DIR / "dispatch_tat.csv", index=False)
    t0, p = stats.ttest_rel(df.dispatch_tat_before_min, df.dispatch_tat_after_min)
    print(f"Dispatch TAT paired t-test: T0={t0:.3f}, p={p:.2e}")

    # ---- 2. TAT step breakdown ----
    steps = pd.DataFrame({
        "step": ["Pick Time", "Pack Time", "Quality Check (QC) Time", "Dispatch Delay"],
        "before_min": [50, 25, 20, 55],
        "after_min": [33, 17, 12, 28],
    })
    steps["improvement_pct"] = (
        (steps.before_min - steps.after_min) / steps.before_min * 100).round(1)
    steps.to_csv(DATA_DIR / "tat_steps.csv", index=False)

    # ---- 3. FMEA (warehouse-specific) ----
    fmea = pd.DataFrame([
        dict(process_step="Picking", failure_mode="Wrong SKU picked",
             effect="RTO / wrong-item complaint", sev=8,
             cause="No barcode scan validation at pick", occ=5,
             controls="Manual visual check only", det=6,
             action="Mandatory barcode scan-to-pick before tote close",
             owner="Warehouse Ops Lead"),
        dict(process_step="Packing", failure_mode="Wrong quantity packed",
             effect="Order accuracy defect", sev=7,
             cause="No pack-station verification step", occ=4,
             controls="Spot checks (10% of orders)", det=6,
             action="Weight-check + barcode validation at pack station",
             owner="Warehouse Ops Lead"),
        dict(process_step="Inventory", failure_mode="System vs. physical mismatch",
             effect="False stock availability / stockout", sev=7,
             cause="No routine cycle counting", occ=5,
             controls="Annual physical count only", det=7,
             action="Weekly ABC-weighted cycle counting", owner="Inventory Manager"),
        dict(process_step="Slotting", failure_mode="Fast movers stored far from pack station",
             effect="Excess pick travel time, missed SLA", sev=5,
             cause="No ABC velocity-based slotting", occ=6,
             controls="Static, first-come shelving", det=4,
             action="Re-slot by ABC classification; review quarterly",
             owner="Warehouse Ops Lead"),
        dict(process_step="Dispatch", failure_mode="Late handover to courier",
             effect="SLA breach, delivery delay", sev=6,
             cause="No wave scheduling / batch cutoff discipline", occ=5,
             controls="First-in-first-out, ad hoc", det=5,
             action="Wave picking with fixed courier cutoff windows",
             owner="Dispatch Supervisor"),
    ])
    fmea["rpn"] = fmea.sev * fmea.occ * fmea.det
    fmea.to_csv(DATA_DIR / "fmea.csv", index=False)

    # ---- 4. Order volume vs RTO% (correlation analysis, pre-improvement) ----
    rng = np.random.default_rng(SEED + 1)
    days = np.arange(1, 26)
    order_volume = np.round(400 + 60 * np.sin(days / 4) + rng.normal(0, 25, size=len(days))).astype(int)
    order_volume = np.clip(order_volume, 250, None)
    # RTO% rises with volume (picker fatigue / mis-picks under load) + noise
    rto_pct = 4.0 + 0.012 * (order_volume - order_volume.min()) + rng.normal(0, 0.6, size=len(days))
    rto_pct = np.clip(rto_pct, 1.5, None)
    vol_df = pd.DataFrame({"day": days, "order_volume": order_volume,
                            "rto_pct": np.round(rto_pct, 2)})
    vol_df.to_csv(DATA_DIR / "order_volume_rto.csv", index=False)
    r, pr = stats.pearsonr(vol_df.order_volume, vol_df.rto_pct)
    print(f"Order volume vs RTO% correlation: r={r:.3f}, p={pr:.4f}")

    # ---- 5. SKU velocity (for ABC slotting analysis) ----
    rng = np.random.default_rng(SEED + 2)
    n_sku = 60
    # Pareto-like pick volume: a small number of SKUs drive most picks
    ranks = np.arange(1, n_sku + 1)
    base_picks = 5000 / ranks ** 0.9
    picks = np.round(base_picks * rng.uniform(0.85, 1.15, size=n_sku)).astype(int)
    sku = pd.DataFrame({"sku_id": [f"SKU{i:03d}" for i in ranks], "annual_picks": picks})
    sku = sku.sort_values("annual_picks", ascending=False).reset_index(drop=True)
    sku["cum_pct_picks"] = sku.annual_picks.cumsum() / sku.annual_picks.sum() * 100
    sku["sku_rank_pct"] = (sku.index + 1) / len(sku) * 100

    def classify(row):
        if row.cum_pct_picks <= 80:
            return "A"
        elif row.cum_pct_picks <= 95:
            return "B"
        return "C"
    sku["abc_class"] = sku.apply(classify, axis=1)
    sku.to_csv(DATA_DIR / "sku_velocity.csv", index=False)

    # ---- 6. SKU demand history for forecasting / reorder point ----
    rng = np.random.default_rng(SEED + 3)
    weeks = np.arange(1, 13)
    trend = 900 + 12 * weeks
    seasonal = 60 * np.sin(weeks / 2)
    noise = rng.normal(0, 45, size=len(weeks))
    demand = np.round(trend + seasonal + noise).astype(int)
    dem = pd.DataFrame({"week": weeks, "units_shipped": demand})
    dem.to_csv(DATA_DIR / "sku_demand.csv", index=False)

    # ---- 7. Headline KPI summary (before/after) ----
    kpi = pd.DataFrame({
        "kpi": ["Dispatch TAT (min, avg)", "RTO %", "Inventory Accuracy %",
                "Order Accuracy %", "Delivery SLA Adherence %", "Inventory Shrinkage %"],
        "before": [150.0, 8.5, 94.0, 92.0, 82.0, 3.2],
        "after": [90.0, 4.2, 99.1, 98.5, 96.0, 0.9],
    })
    kpi["improvement"] = np.where(
        kpi.kpi.isin(["Inventory Accuracy %", "Order Accuracy %", "Delivery SLA Adherence %"]),
        (kpi.after - kpi.before),
        (kpi.before - kpi.after))
    kpi["improvement_pct"] = (kpi.improvement.abs() / kpi.before * 100).round(1)
    kpi.to_csv(DATA_DIR / "kpi_summary.csv", index=False)

    print("All data files written to", DATA_DIR)


if __name__ == "__main__":
    main()
