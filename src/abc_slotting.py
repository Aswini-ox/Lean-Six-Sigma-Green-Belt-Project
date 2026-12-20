"""
abc_slotting.py
------------------
ABC (Pareto-based) SKU velocity classification, used to justify
velocity-based warehouse slotting: A-class SKUs (top ~80% of picks) get
prime slots closest to the pack station, cutting pick-travel time.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

CLASS_COLORS = {"A": "#c0392b", "B": "#af601a", "C": "#2874a6"}


def run():
    df = pd.read_csv(DATA_DIR / "sku_velocity.csv")

    fig, ax1 = plt.subplots(figsize=(8.5, 5))
    colors = df["abc_class"].map(CLASS_COLORS)
    ax1.bar(range(len(df)), df["annual_picks"], color=colors, width=1.0)
    ax1.set_xlabel("SKU rank (highest to lowest pick volume)")
    ax1.set_ylabel("Annual picks")

    ax2 = ax1.twinx()
    ax2.plot(range(len(df)), df["cum_pct_picks"], color="black", linewidth=1.5)
    ax2.axhline(80, color="gray", linestyle=":", linewidth=1)
    ax2.axhline(95, color="gray", linestyle=":", linewidth=1)
    ax2.set_ylabel("Cumulative % of picks")
    ax2.set_ylim(0, 105)

    class_counts = df["abc_class"].value_counts()
    handles = [plt.Rectangle((0, 0), 1, 1, color=CLASS_COLORS[c]) for c in ["A", "B", "C"]]
    labels = [f"Class {c}: {class_counts.get(c, 0)} SKUs" for c in ["A", "B", "C"]]
    ax1.legend(handles, labels, fontsize=9, loc="center right")

    ax1.set_title("ABC SKU Velocity Classification for Warehouse Slotting")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "abc_slotting.png")
    plt.close(fig)

    summary = df.groupby("abc_class").agg(
        sku_count=("sku_id", "count"),
        pct_of_skus=("sku_id", lambda s: len(s) / len(df) * 100),
        pct_of_picks=("annual_picks", lambda s: s.sum() / df["annual_picks"].sum() * 100),
    ).reindex(["A", "B", "C"])
    return summary


if __name__ == "__main__":
    print(run())
