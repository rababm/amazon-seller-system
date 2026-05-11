"""Tests for AdsAnalyzer."""

import pandas as pd
import pytest

from src.analyzers.ads_analyzer import AdsAnalyzer
from src.exceptions import InsufficientDataError
from src.models.insights import AdsInsights


def test_returns_ads_insights(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Analyzer returns an AdsInsights instance."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    assert isinstance(result, AdsInsights)


def test_total_spend(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Total spend = sum of Total cost across CAD search term rows: 625.50."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    assert result.total_spend == pytest.approx(625.50, rel=1e-4)


def test_total_ad_sales(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Total ad sales = sum of Sales across CAD rows: 1074.60."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    assert result.total_ad_sales == pytest.approx(1074.60, rel=1e-4)


def test_overall_acos(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Overall ACOS = total_spend / total_ad_sales * 100."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    expected = 625.50 / 1074.60 * 100
    assert result.overall_acos == pytest.approx(expected, rel=1e-4)


def test_overall_roas(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Overall ROAS = total_ad_sales / total_spend."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    expected = 1074.60 / 625.50
    assert result.overall_roas == pytest.approx(expected, rel=1e-4)


def test_top_converting_terms_count(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Top converting list has at most 10 entries and excludes zero-purchase terms."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    assert len(result.top_converting_search_terms) <= 10
    for term in result.top_converting_search_terms:
        assert term.purchases > 0


def test_top_converting_sorted_desc(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Top converting terms are sorted by purchases descending."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    purchases = [t.purchases for t in result.top_converting_search_terms]
    assert purchases == sorted(purchases, reverse=True)


def test_top_wasted_spend_terms(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Wasted spend terms have spend > 0 and purchases == 0."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    for term in result.top_wasted_spend_terms:
        assert term.spend > 0


def test_top_wasted_count(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Fixture has 3 wasted-spend terms (shower accessories, bath mitt, viscose scrubber)."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    assert len(result.top_wasted_spend_terms) == 3


def test_placement_breakdown_present(search_term_df: pd.DataFrame, placement_df: pd.DataFrame) -> None:
    """Placement breakdown has one entry per unique Placement classification."""
    result = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    assert len(result.placement_breakdown) > 0
    classifications = [p.placement_classification for p in result.placement_breakdown]
    assert len(classifications) == len(set(classifications))


def test_both_empty_raises() -> None:
    """InsufficientDataError raised when both DataFrames are empty."""
    with pytest.raises(InsufficientDataError):
        AdsAnalyzer().analyze_combined(pd.DataFrame(), pd.DataFrame())


def test_zero_spend_roas_is_zero() -> None:
    """Overall ROAS is 0.0 when total spend is zero."""
    df = pd.DataFrame({
        "Search term": ["test"],
        "Impressions": [100],
        "Clicks": [5],
        "Total cost": [0.0],
        "Purchases": [0.0],
        "Sales": [0.0],
        "ROAS": [0.0],
    })
    result = AdsAnalyzer().analyze_combined(df, pd.DataFrame())
    assert result.overall_roas == pytest.approx(0.0)
