"""
control_charts.py
-------------------
I-MR chart for Dispatch TAT (before/after) and a p-chart for RTO% across
the daily order-volume series, used in the Control phase to confirm the
improved process is statistically stable, not just improved on average.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
D2_N2 = 1.128


def imr_stats(series: pd.Series):
    x = series.values
    mr = np.abs(np.diff(x))
    mr_bar = mr.mean()
    x_bar = x.mean()
    sigma_hat = mr_bar / D2_N2
    ucl_i = x_bar + 3 * sigma_hat
    lcl_i = max(x_bar - 3 * sigma_hat, 0)
    ucl_mr = 3.267 * mr_bar
    return {"x_bar": x_bar, "mr_bar": mr_bar, "sigma_hat": sigma_hat,
            "ucl_i": ucl_i, "lcl_i": lcl_i, "ucl_mr": ucl_mr, "mr": mr}


def plot_imr(series, title, filename, ylabel="Dispatch TAT (min)"):
    s = imr_stats(series)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    obs = np.arange(1, len(series) + 1)
    ax1.plot(obs, series, marker="o", color="#2471a3")
    ax1.axhline(s["x_bar"], color="black", linewidth=1, label=f"CL = {s['x_bar']:.1f}")
    ax1.axhline(s["ucl_i"], color="red", linestyle="--", linewidth=1, label=f"UCL = {s['ucl_i']:.1f}")
    ax1.axhline(s["lcl_i"], color="red", linestyle="--", linewidth=1, label=f"LCL = {s['lcl_i']:.1f}")
    ax1.set_ylabel(ylabel)
    ax1.set_title(f"Individuals Chart — {title}")
    ax1.legend(fontsize=8, loc="upper right")

    mr_obs = np.arange(2, len(series) + 1)
    ax2.plot(mr_obs, s["mr"], marker="o", color="#7d3c98")
    ax2.axhline(s["mr_bar"], color="black", linewidth=1, label=f"CL = {s['mr_bar']:.1f}")
    ax2.axhline(s["ucl_mr"], color="red", linestyle="--", linewidth=1, label=f"UCL = {s['ucl_mr']:.1f}")
    ax2.set_ylabel("Moving range")
    ax2.set_xlabel("Order #")
    ax2.set_title("Moving Range Chart")
    ax2.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIG_DIR / filename)
    plt.close(fig)
    return s


def plot_p_chart(rto_pct: pd.Series, order_volume: pd.Series, filename="p_chart_rto.png"):
    """p-chart for RTO% treating each day's RTO% as a proportion with
    variable subgroup size (daily order volume)."""
    p_bar = (rto_pct / 100 * order_volume).sum() / order_volume.sum()
    n_bar = order_volume.mean()
    sigma_p = np.sqrt(p_bar * (1 - p_bar) / n_bar)
    ucl = min((p_bar + 3 * sigma_p) * 100, 100)
    lcl = max((p_bar - 3 * sigma_p) * 100, 0)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    days = np.arange(1, len(rto_pct) + 1)
    ax.plot(days, rto_pct, marker="o", color="#af601a")
    ax.axhline(p_bar * 100, color="black", linewidth=1, label=f"CL = {p_bar*100:.2f}%")
    ax.axhline(ucl, color="red", linestyle="--", linewidth=1, label=f"UCL = {ucl:.2f}%")
    ax.axhline(lcl, color="red", linestyle="--", linewidth=1, label=f"LCL = {lcl:.2f}%")
    ax.set_xlabel("Day")
    ax.set_ylabel("RTO %")
    ax.set_title("p-Chart — Daily RTO % (Pre-Improvement Baseline)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / filename)
    plt.close(fig)
    return {"p_bar_pct": p_bar * 100, "ucl": ucl, "lcl": lcl}


def run():
    df = pd.read_csv(DATA_DIR / "dispatch_tat.csv")
    before_stats = plot_imr(df["dispatch_tat_before_min"], "Before Implementation",
                             "control_chart_before.png")
    after_stats = plot_imr(df["dispatch_tat_after_min"], "After Implementation",
                            "control_chart_after.png")
    vol = pd.read_csv(DATA_DIR / "order_volume_rto.csv")
    p_stats = plot_p_chart(vol["rto_pct"], vol["order_volume"])
    return before_stats, after_stats, p_stats


if __name__ == "__main__":
    b, a, p = run()
    print(b, a, p)
