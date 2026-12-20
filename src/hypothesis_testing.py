"""
hypothesis_testing.py
----------------------
Normality check (Shapiro-Wilk) + paired t-test on Dispatch TAT before/after,
plus effect size (Cohen's d). Same rigor as the checkout-time edition,
retargeted to Dispatch TAT.
"""
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FIG_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 150, "font.size": 10})


def load_data():
    return pd.read_csv(DATA_DIR / "dispatch_tat.csv")


def normality_check(df):
    results = {}
    for col, label in [("dispatch_tat_before_min", "before"),
                        ("dispatch_tat_after_min", "after")]:
        stat, p = stats.shapiro(df[col])
        results[label] = {"W": stat, "p": p, "normal_at_95pct": p > 0.05}
    return results


def paired_t_test(df):
    before = df["dispatch_tat_before_min"]
    after = df["dispatch_tat_after_min"]
    t_stat, p_value = stats.ttest_rel(before, after)
    diff = before - after
    cohens_d = diff.mean() / diff.std(ddof=1)
    n = len(df)
    t_crit = stats.t.ppf(0.975, df=n - 1)
    return {
        "n": n, "mean_before": before.mean(), "mean_after": after.mean(),
        "mean_diff": diff.mean(), "t_statistic": t_stat,
        "t_critical_2tail_95pct": t_crit, "p_value": p_value,
        "cohens_d": cohens_d, "reject_h0": bool(abs(t_stat) > t_crit),
    }


def plot_histograms(df):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    for ax, col, title, color in [
        (axes[0], "dispatch_tat_before_min", "Before Implementation", "#c0392b"),
        (axes[1], "dispatch_tat_after_min", "After Implementation", "#1e8449"),
    ]:
        ax.hist(df[col], bins=7, color=color, alpha=0.75, edgecolor="white")
        ax.axvline(df[col].mean(), color="black", linestyle="--", linewidth=1,
                   label=f"mean = {df[col].mean():.1f}")
        ax.set_title(title)
        ax.set_xlabel("Dispatch TAT (min)")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Frequency")
    fig.suptitle("Distribution of Dispatch Turnaround Time (TAT)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "histograms_before_after.png")
    plt.close(fig)


def plot_probability_plots(df):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, col, title in [
        (axes[0], "dispatch_tat_before_min", "Before Implementation"),
        (axes[1], "dispatch_tat_after_min", "After Implementation"),
    ]:
        stats.probplot(df[col], dist="norm", plot=ax)
        ax.set_title(title)
    fig.suptitle("Normal Probability Plot of Dispatch TAT")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "probability_plots_before_after.png")
    plt.close(fig)


def run():
    df = load_data()
    norm = normality_check(df)
    ttest = paired_t_test(df)
    plot_histograms(df)
    plot_probability_plots(df)
    return norm, ttest


if __name__ == "__main__":
    norm, ttest = run()
    print(norm)
    print(ttest)
