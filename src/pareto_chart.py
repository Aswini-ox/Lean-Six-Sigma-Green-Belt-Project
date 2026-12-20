"""
pareto_chart.py
-----------------
Pareto chart of Dispatch TAT drivers (Pick / Pack / QC / Dispatch Delay),
sorted descending with a cumulative-% line — the Define-phase equivalent
of "where is TAT actually being lost."
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def run():
    df = pd.read_csv(DATA_DIR / "tat_steps.csv").sort_values(
        "before_min", ascending=False).reset_index(drop=True)
    df["cum_pct"] = df["before_min"].cumsum() / df["before_min"].sum() * 100

    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.bar(df["step"], df["before_min"], color="#2874a6")
    ax1.set_ylabel("Time (min)")
    ax1.set_xticks(range(len(df)))
    ax1.set_xticklabels(df["step"], rotation=20, ha="right", fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(df["step"], df["cum_pct"], color="#c0392b", marker="o")
    ax2.axhline(80, color="gray", linestyle=":", linewidth=1)
    ax2.set_ylabel("Cumulative %")
    ax2.set_ylim(0, 110)

    ax1.set_title("Pareto Chart — Contribution to Dispatch TAT (Before)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "pareto_chart.png")
    plt.close(fig)
    return df


if __name__ == "__main__":
    print(run())
