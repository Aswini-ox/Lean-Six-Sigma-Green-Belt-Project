"""
fishbone_diagram.py
---------------------
Draws an Ishikawa / fishbone diagram for RTO (Return-to-Origin) root causes
across five standard categories: People, Process, Systems, Materials, and
Environment. Built with matplotlib patches/lines rather than an external
diagramming tool, so it regenerates deterministically from this script.
"""
import matplotlib.pyplot as plt
from pathlib import Path

FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

CAUSES = {
    "People": ["Undertrained pickers", "High agency-staff turnover", "No scan-compliance accountability"],
    "Process": ["No wave/batch cutoff discipline", "Manual pick confirmation", "No standard work for peak days"],
    "Systems": ["WMS-carrier system not integrated", "No real-time inventory sync", "Barcode scan not enforced"],
    "Materials": ["Packaging damage in transit", "Mislabeled cartons", "Wrong SKU substituted at pick"],
    "Environment": ["Address/PIN mismatch at handover", "Peak-season volume spikes", "Courier pickup delays"],
}


def run():
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")

    # spine
    spine_y = 3.5
    ax.plot([1.2, 9.6], [spine_y, spine_y], color="black", linewidth=2)
    # head (effect)
    ax.annotate("RTO\n(Return to Origin)",
                xy=(9.6, spine_y), xytext=(10.6, spine_y),
                fontsize=11, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.4", fc="#c0392b", ec="none", alpha=0.9),
                color="white",
                arrowprops=dict(arrowstyle="-", color="black", linewidth=2))

    categories = list(CAUSES.keys())
    n = len(categories)
    xs = [2.2 + i * 1.5 for i in range(n)]
    colors = ["#2874a6", "#af601a", "#1e8449", "#7d3c98", "#b7950b"]

    for i, (cat, x) in enumerate(zip(categories, xs)):
        above = i % 2 == 0
        y_label = spine_y + 2.6 if above else spine_y - 2.6
        # diagonal bone to spine
        ax.plot([x, x + (0.9 if above else -0.9)], [y_label - (0.3 if above else -0.3), spine_y],
                color=colors[i], linewidth=1.6)
        ax.text(x, y_label, cat, fontsize=11, fontweight="bold", color=colors[i],
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=colors[i], linewidth=1.5))
        for j, cause in enumerate(CAUSES[cat]):
            frac = (j + 1) / (len(CAUSES[cat]) + 1)
            cy = y_label + (spine_y - y_label) * frac * 0.85
            cx = x + (0.9 if above else -0.9) * frac * 0.7
            ax.text(cx, cy, f"- {cause}", fontsize=8.3, ha="center",
                    va="center", color="#222222")

    ax.set_title("Fishbone (Ishikawa) Diagram — Root Causes of RTO", fontsize=13, fontweight="bold", pad=15)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fishbone_rto.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    run()
    print("Fishbone diagram written.")
