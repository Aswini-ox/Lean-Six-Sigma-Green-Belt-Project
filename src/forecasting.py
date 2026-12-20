"""
forecasting.py
----------------
FC inventory / replenishment forecasting: moving average vs. exponential
smoothing for a fast-moving SKU, benchmarked on MAE/RMSE, converted into a
reorder point + safety stock recommendation to prevent stockouts and
inventory mismatch.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def moving_average_forecast(series, window=2):
    return series.rolling(window=window).mean().shift(1)


def exponential_smoothing_forecast(series, alpha=0.4):
    fc = [series.iloc[0]]
    for t in range(1, len(series)):
        fc.append(alpha * series.iloc[t - 1] + (1 - alpha) * fc[-1])
    return pd.Series(fc, index=series.index)


def error_metrics(actual, forecast):
    mask = forecast.notna()
    err = actual[mask] - forecast[mask]
    return {"MAE": err.abs().mean(), "RMSE": np.sqrt((err ** 2).mean())}


def reorder_point(series, lead_time_weeks=1.0, service_z=1.65):
    mu = series.mean()
    sigma = series.std(ddof=1)
    safety_stock = service_z * sigma * np.sqrt(lead_time_weeks)
    rop = mu * lead_time_weeks + safety_stock
    return {"avg_weekly_demand": mu, "std_weekly_demand": sigma,
            "safety_stock": safety_stock, "reorder_point": rop}


def run():
    dem = pd.read_csv(DATA_DIR / "sku_demand.csv")
    demand = dem["units_shipped"]

    ma = moving_average_forecast(demand, window=2)
    ses = exponential_smoothing_forecast(demand, alpha=0.4)
    ma_err = error_metrics(demand, ma)
    ses_err = error_metrics(demand, ses)
    rop = reorder_point(demand)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(dem["week"], demand, marker="o", label="Actual units shipped", color="#212f3c")
    ax.plot(dem["week"], ma, marker="s", linestyle="--",
            label=f"2-week Moving Average (MAE={ma_err['MAE']:.0f})", color="#2874a6")
    ax.plot(dem["week"], ses, marker="^", linestyle="--",
            label=f"Exp. Smoothing, α=0.4 (MAE={ses_err['MAE']:.0f})", color="#af601a")
    ax.axhline(rop["reorder_point"], color="#c0392b", linestyle=":",
               label=f"Reorder point ≈ {rop['reorder_point']:.0f} units")
    ax.set_xlabel("Week")
    ax.set_ylabel("Units shipped")
    ax.set_title("FC Inventory Forecast vs. Actual — Fast-Moving SKU")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "forecast_comparison.png")
    plt.close(fig)

    return {"moving_average_error": ma_err, "exp_smoothing_error": ses_err,
            "reorder_point": rop}


if __name__ == "__main__":
    print(run())
