"""Tests for Aggregator."""

import pytest

from src.aggregator import Aggregator
from src.analyzers.ads_analyzer import AdsAnalyzer
from src.analyzers.financials_analyzer import FinancialsAnalyzer
from src.analyzers.inventory_analyzer import InventoryAnalyzer
from src.analyzers.traffic_analyzer import TrafficAnalyzer
from src.models.insights import AllInsights


@pytest.fixture
def all_insights(business_df, search_term_df, placement_df, inventory_df, transaction_df):
    """Build a fully populated AllInsights from fixture DataFrames."""
    traffic = TrafficAnalyzer().analyze(business_df)
    ads = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    inventory = InventoryAnalyzer().analyze(inventory_df)
    financials = FinancialsAnalyzer().analyze(transaction_df)
    return Aggregator().aggregate(traffic, ads, inventory, financials)


def test_returns_all_insights(all_insights: AllInsights) -> None:
    """Aggregator returns an AllInsights instance."""
    assert isinstance(all_insights, AllInsights)


def test_traffic_preserved(all_insights: AllInsights) -> None:
    """Traffic insights are preserved exactly as computed."""
    assert all_insights.traffic.total_sessions == 300
    assert all_insights.traffic.conversion_rate_flag == "warning"


def test_ads_preserved(all_insights: AllInsights) -> None:
    """Ads insights are preserved exactly as computed."""
    assert all_insights.ads.total_spend == pytest.approx(625.50, rel=1e-4)


def test_inventory_preserved(all_insights: AllInsights) -> None:
    """Inventory insights are preserved exactly as computed."""
    assert all_insights.inventory.available_units == 81
    assert all_insights.inventory.health_flag == "healthy"


def test_financials_preserved(all_insights: AllInsights) -> None:
    """Financials insights are preserved exactly as computed."""
    assert all_insights.financials.total_units_sold == 6
    assert all_insights.financials.total_gross_revenue == pytest.approx(143.70, rel=1e-4)


def test_aggregator_no_side_effects(business_df, search_term_df, placement_df, inventory_df, transaction_df) -> None:
    """Calling aggregate twice with the same inputs returns equal results."""
    traffic = TrafficAnalyzer().analyze(business_df)
    ads = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    inventory = InventoryAnalyzer().analyze(inventory_df)
    financials = FinancialsAnalyzer().analyze(transaction_df)
    agg = Aggregator()
    result_a = agg.aggregate(traffic, ads, inventory, financials)
    result_b = agg.aggregate(traffic, ads, inventory, financials)
    assert result_a.traffic.total_sessions == result_b.traffic.total_sessions
    assert result_a.financials.net_revenue == pytest.approx(result_b.financials.net_revenue)
