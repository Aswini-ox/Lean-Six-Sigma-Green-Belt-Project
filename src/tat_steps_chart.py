"""
tat_steps_chart.py
--------------------
Grouped bar chart: Pick / Pack / QC / Dispatch Delay time, before vs after.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def run():
    df = pd.read_csv(DATA_DIR / "tat_steps.csv")
    x = np.arange(len(df))
    width = 0.35
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(x - width / 2, df["before_min"], width, label="Before", color="#c0392b")
    ax.bar(x + width / 2, df["after_min"], width, label="After", color="#1e8449")
    ax.set_xticks(x)
    ax.set_xticklabels(df["step"], rotation=15, ha="right", fontsize=9)
    ax.set_ylabel("Time (min)")
    ax.set_title("Dispatch TAT by Sub-Process — Before vs. After")
    for i, row in df.iterrows():
        ax.annotate(f"-{row['improvement_pct']:.0f}%",
                    (i + width / 2, row["after_min"]),
                    textcoords="offset points", xytext=(0, 5),
                    ha="center", fontsize=8, color="#1e8449", fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "tat_steps_before_after.png")
    plt.close(fig)
    return df


if __name__ == "__main__":
    print(run())
