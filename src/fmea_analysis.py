"""
fmea_analysis.py
------------------
Warehouse FMEA — sorted RPN bar chart with a priority threshold line.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def run(rpn_threshold: int = 200):
    df = pd.read_csv(DATA_DIR / "fmea.csv").sort_values("rpn", ascending=True)
    colors = ["#c0392b" if v >= rpn_threshold else "#2874a6" for v in df["rpn"]]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.barh(df["failure_mode"], df["rpn"], color=colors)
    ax.axvline(rpn_threshold, color="black", linestyle="--", linewidth=1,
               label=f"Priority threshold (RPN={rpn_threshold})")
    ax.set_xlabel("Risk Priority Number (RPN = SEV x OCC x DET)")
    ax.set_title("FMEA — Risk Priority Ranking (Warehouse Fulfillment)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fmea_rpn_chart.png")
    plt.close(fig)
    return df.sort_values("rpn", ascending=False)


if __name__ == "__main__":
    print(run()[["failure_mode", "sev", "occ", "det", "rpn"]].to_string(index=False))
