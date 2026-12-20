"""
Basic unit tests for the warehouse DMAIC analysis modules.
Run with: pytest tests/
"""
import sys
from pathlib import Path
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hypothesis_testing import paired_t_test  # noqa: E402
from control_charts import imr_stats, plot_p_chart  # noqa: E402
from forecasting import moving_average_forecast, exponential_smoothing_forecast, reorder_point  # noqa: E402


def test_paired_t_test_detects_significant_reduction():
    df = pd.DataFrame({
        "dispatch_tat_before_min": [150, 152, 148, 151, 149, 153, 147, 150,
                                     151, 149, 150, 148, 152, 151, 149, 150,
                                     148, 151, 149, 152],
        "dispatch_tat_after_min": [90, 92, 88, 91, 89, 93, 87, 90, 91, 89,
                                    90, 88, 92, 91, 89, 90, 88, 91, 89, 92],
    })
    result = paired_t_test(df)
    assert result["mean_diff"] == pytest.approx(60.0, abs=0.5)
    assert bool(result["reject_h0"]) is True
    assert result["n"] == 20


def test_imr_limits_symmetric_and_ordered():
    s = pd.Series([100, 105, 95, 102, 98, 110, 92, 101, 99, 100])
    stats_ = imr_stats(s)
    assert stats_["ucl_i"] > stats_["x_bar"] > stats_["lcl_i"]
    assert abs((stats_["ucl_i"] - stats_["x_bar"]) -
               (stats_["x_bar"] - stats_["lcl_i"])) < 1e-6


def test_p_chart_limits_bracket_zero_to_hundred():
    rto = pd.Series([4.0, 5.0, 3.5, 6.0, 4.5, 5.5])
    vol = pd.Series([400, 420, 390, 450, 410, 430])
    stats_ = plot_p_chart(rto, vol, filename="test_p_chart.png")
    assert 0 <= stats_["lcl"] < stats_["p_bar_pct"] < stats_["ucl"] <= 100


def test_moving_average_forecast_shifts_correctly():
    s = pd.Series([900, 950, 1000, 1050])
    ma = moving_average_forecast(s, window=2)
    assert ma.iloc[2] == 925
    assert pd.isna(ma.iloc[0])


def test_exponential_smoothing_bounded():
    s = pd.Series([900, 1000, 850, 950, 1100])
    ses = exponential_smoothing_forecast(s, alpha=0.4)
    assert ses.min() >= s.min() - 1
    assert ses.max() <= s.max() + 1


def test_reorder_point_increases_with_service_level_and_lead_time():
    s = pd.Series([900, 950, 880, 970, 910, 990])
    low = reorder_point(s, lead_time_weeks=1, service_z=1.0)
    high = reorder_point(s, lead_time_weeks=1, service_z=2.0)
    assert high["reorder_point"] > low["reorder_point"]
    longer = reorder_point(s, lead_time_weeks=2, service_z=1.65)
    assert longer["reorder_point"] > low["reorder_point"]
