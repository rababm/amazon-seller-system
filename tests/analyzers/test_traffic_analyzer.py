"""Tests for TrafficAnalyzer."""

import pandas as pd
import pytest

from src.analyzers.traffic_analyzer import TrafficAnalyzer
from src.exceptions import InsufficientDataError
from src.models.insights import TrafficInsights


def _make_business_df(sessions: int, page_views: int, units: int) -> pd.DataFrame:
    return pd.DataFrame({
        "Sessions – Total": [float(sessions)],
        "Page views – Total": [float(page_views)],
        "Units ordered": [float(units)],
    })


def test_returns_traffic_insights(business_df: pd.DataFrame) -> None:
    """Analyzer returns a TrafficInsights instance."""
    result = TrafficAnalyzer().analyze(business_df)
    assert isinstance(result, TrafficInsights)


def test_total_sessions(business_df: pd.DataFrame) -> None:
    """Total sessions sums all rows: 200 + 100 = 300."""
    result = TrafficAnalyzer().analyze(business_df)
    assert result.total_sessions == 300


def test_total_page_views(business_df: pd.DataFrame) -> None:
    """Total page views sums all rows: 300 + 150 = 450."""
    result = TrafficAnalyzer().analyze(business_df)
    assert result.total_page_views == 450


def test_conversion_rate(business_df: pd.DataFrame) -> None:
    """CVR = 35 / 300 * 100 ≈ 11.67%."""
    result = TrafficAnalyzer().analyze(business_df)
    assert result.conversion_rate == pytest.approx(35 / 300 * 100, rel=1e-4)


def test_flag_warning(business_df: pd.DataFrame) -> None:
    """Fixture CVR ~11.67% falls in warning range (10–15%)."""
    result = TrafficAnalyzer().analyze(business_df)
    assert result.conversion_rate_flag == "warning"


def test_flag_critical() -> None:
    """CVR < 10% produces 'critical' flag."""
    df = _make_business_df(sessions=100, page_views=150, units=9)
    result = TrafficAnalyzer().analyze(df)
    assert result.conversion_rate == pytest.approx(9.0)
    assert result.conversion_rate_flag == "critical"


def test_flag_warning_boundary_low() -> None:
    """CVR exactly 10% is 'warning', not 'critical'."""
    df = _make_business_df(sessions=100, page_views=150, units=10)
    result = TrafficAnalyzer().analyze(df)
    assert result.conversion_rate_flag == "warning"


def test_flag_warning_boundary_high() -> None:
    """CVR exactly 15% is 'warning', not 'healthy'."""
    df = _make_business_df(sessions=100, page_views=150, units=15)
    result = TrafficAnalyzer().analyze(df)
    assert result.conversion_rate_flag == "warning"


def test_flag_healthy() -> None:
    """CVR > 15% produces 'healthy' flag."""
    df = _make_business_df(sessions=100, page_views=150, units=16)
    result = TrafficAnalyzer().analyze(df)
    assert result.conversion_rate_flag == "healthy"


def test_empty_dataframe_raises() -> None:
    """InsufficientDataError raised for empty DataFrame."""
    with pytest.raises(InsufficientDataError):
        TrafficAnalyzer().analyze(pd.DataFrame())


def test_zero_sessions_raises() -> None:
    """InsufficientDataError raised when total sessions is zero."""
    df = _make_business_df(sessions=0, page_views=0, units=0)
    with pytest.raises(InsufficientDataError):
        TrafficAnalyzer().analyze(df)
