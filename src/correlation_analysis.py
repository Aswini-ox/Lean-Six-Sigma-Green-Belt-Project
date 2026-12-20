"""
correlation_analysis.py
--------------------------
New technique vs. the source project: quantifies the relationship between
daily order volume and RTO%, to test the hypothesis (raised in the
fishbone diagram) that RTO is partly volume-driven — pickers under load
make more mis-picks — rather than purely random.
"""
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def run():
    df = pd.read_csv(DATA_DIR / "order_volume_rto.csv")
    r, p = stats.pearsonr(df["order_volume"], df["rto_pct"])
    slope, intercept, r_value, p_value, std_err = stats.linregress(
        df["order_volume"], df["rto_pct"])

    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.scatter(df["order_volume"], df["rto_pct"], color="#2874a6", alpha=0.8, edgecolor="white")
    xs = pd.Series([df["order_volume"].min(), df["order_volume"].max()])
    ax.plot(xs, intercept + slope * xs, color="#c0392b", linewidth=2,
            label=f"r = {r:.2f} (p = {p:.4f})")
    ax.set_xlabel("Daily Order Volume")
    ax.set_ylabel("RTO %")
    ax.set_title("Order Volume vs. RTO % — Pre-Improvement Baseline")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "correlation_volume_rto.png")
    plt.close(fig)

    return {"pearson_r": r, "p_value": p, "slope": slope, "intercept": intercept}


if __name__ == "__main__":
    print(run())
