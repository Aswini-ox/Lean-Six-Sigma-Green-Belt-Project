"""
main.py
--------
Runs the full warehouse / fulfillment DMAIC analysis pipeline end to end.
Run from the project root: python src/main.py
"""
import json
from pathlib import Path

import generate_data
import pareto_chart
import tat_steps_chart
import hypothesis_testing
import fishbone_diagram
import correlation_analysis
import fmea_analysis
import abc_slotting
import control_charts
import forecasting

OUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
OUT_DIR.mkdir(exist_ok=True)


def main():
    print("1. Generating data"); generate_data.main()

    print("2. Pareto chart (Dispatch TAT drivers)")
    pareto_df = pareto_chart.run()

    print("3. TAT step before/after chart")
    steps_df = tat_steps_chart.run()

    print("4. Normality check + paired t-test (Dispatch TAT)")
    norm, ttest = hypothesis_testing.run()

    print("5. Fishbone diagram (RTO root causes)")
    fishbone_diagram.run()

    print("6. Correlation analysis (order volume vs RTO%)")
    corr = correlation_analysis.run()

    print("7. FMEA risk ranking")
    fmea_df = fmea_analysis.run()

    print("8. ABC slotting analysis")
    abc_summary = abc_slotting.run()

    print("9. Control charts (I-MR + p-chart)")
    before_stats, after_stats, p_stats = control_charts.run()

    print("10. FC inventory forecasting")
    fc_results = forecasting.run()

    kpi = __import__("pandas").read_csv(OUT_DIR.parent / "data" / "kpi_summary.csv")

    summary = {
        "tat_total_before_min": float(steps_df["before_min"].sum()),
        "tat_total_after_min": float(steps_df["after_min"].sum()),
        "tat_improvement_pct": float(
            (steps_df["before_min"].sum() - steps_df["after_min"].sum())
            / steps_df["before_min"].sum() * 100),
        "t_statistic": ttest["t_statistic"],
        "t_critical": ttest["t_critical_2tail_95pct"],
        "p_value": ttest["p_value"],
        "cohens_d": ttest["cohens_d"],
        "reject_h0": bool(ttest["reject_h0"]),
        "shapiro_before_p": norm["before"]["p"],
        "shapiro_after_p": norm["after"]["p"],
        "control_before_CL": before_stats["x_bar"],
        "control_after_CL": after_stats["x_bar"],
        "p_chart_cl_pct": p_stats["p_bar_pct"],
        "p_chart_ucl_pct": p_stats["ucl"],
        "corr_r": corr["pearson_r"],
        "corr_p": corr["p_value"],
        "ma_mae": fc_results["moving_average_error"]["MAE"],
        "ses_mae": fc_results["exp_smoothing_error"]["MAE"],
        "reorder_point": fc_results["reorder_point"]["reorder_point"],
        "safety_stock": fc_results["reorder_point"]["safety_stock"],
        "top_fmea_risk": fmea_df.iloc[0]["failure_mode"],
        "top_fmea_rpn": int(fmea_df.iloc[0]["rpn"]),
        "abc_a_sku_pct": float(abc_summary.loc["A", "pct_of_skus"]),
        "abc_a_pick_pct": float(abc_summary.loc["A", "pct_of_picks"]),
    }
    for _, row in kpi.iterrows():
        key = row["kpi"].lower().replace(" ", "_").replace("(", "").replace(")", "").replace("%", "pct").replace(",", "")
        summary[f"kpi_{key}_before"] = float(row["before"])
        summary[f"kpi_{key}_after"] = float(row["after"])

    with open(OUT_DIR / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print("\nAll figures written to outputs/figures/")
    print("Summary written to outputs/summary.json")


if __name__ == "__main__":
    main()
