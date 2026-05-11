"""Tests for InventoryAnalyzer."""

import pandas as pd
import pytest

from src.analyzers.inventory_analyzer import InventoryAnalyzer
from src.exceptions import InsufficientDataError
from src.models.insights import InventoryInsights


def _make_inventory_df(available: int, days: float, sell_through: float, storage_cost: float) -> pd.DataFrame:
    return pd.DataFrame({
        "available": [float(available)],
        "days-of-supply": [days],
        "sell-through": [sell_through],
        "estimated-storage-cost-next-month": [storage_cost],
    })


def test_returns_inventory_insights(inventory_df: pd.DataFrame) -> None:
    """Analyzer returns an InventoryInsights instance."""
    result = InventoryAnalyzer().analyze(inventory_df)
    assert isinstance(result, InventoryInsights)


def test_available_units(inventory_df: pd.DataFrame) -> None:
    """Available units match fixture value of 81."""
    result = InventoryAnalyzer().analyze(inventory_df)
    assert result.available_units == 81


def test_days_of_supply(inventory_df: pd.DataFrame) -> None:
    """Days of supply matches fixture value of 61."""
    result = InventoryAnalyzer().analyze(inventory_df)
    assert result.days_of_supply == pytest.approx(61.0)


def test_sell_through_rate(inventory_df: pd.DataFrame) -> None:
    """Sell-through rate matches fixture value of 1.14."""
    result = InventoryAnalyzer().analyze(inventory_df)
    assert result.sell_through_rate == pytest.approx(1.14)


def test_storage_cost(inventory_df: pd.DataFrame) -> None:
    """Estimated storage cost matches fixture value of 0.92."""
    result = InventoryAnalyzer().analyze(inventory_df)
    assert result.estimated_storage_cost_next_month == pytest.approx(0.92)


def test_flag_healthy(inventory_df: pd.DataFrame) -> None:
    """Fixture days-of-supply=61 falls in healthy range (60–180)."""
    result = InventoryAnalyzer().analyze(inventory_df)
    assert result.health_flag == "healthy"


def test_flag_restock_urgent() -> None:
    """days_of_supply < 30 → 'restock_urgent'."""
    df = _make_inventory_df(available=10, days=29.9, sell_through=1.0, storage_cost=0.5)
    result = InventoryAnalyzer().analyze(df)
    assert result.health_flag == "restock_urgent"


def test_flag_restock_soon_boundary_low() -> None:
    """days_of_supply == 30 → 'restock_soon'."""
    df = _make_inventory_df(available=20, days=30.0, sell_through=1.0, storage_cost=0.5)
    result = InventoryAnalyzer().analyze(df)
    assert result.health_flag == "restock_soon"


def test_flag_restock_soon() -> None:
    """days_of_supply == 45 → 'restock_soon'."""
    df = _make_inventory_df(available=30, days=45.0, sell_through=1.0, storage_cost=0.5)
    result = InventoryAnalyzer().analyze(df)
    assert result.health_flag == "restock_soon"


def test_flag_restock_soon_boundary_high() -> None:
    """days_of_supply == 60 → 'restock_soon'."""
    df = _make_inventory_df(available=50, days=60.0, sell_through=1.0, storage_cost=0.5)
    result = InventoryAnalyzer().analyze(df)
    assert result.health_flag == "restock_soon"


def test_flag_healthy_boundary_high() -> None:
    """days_of_supply == 180 → 'healthy'."""
    df = _make_inventory_df(available=200, days=180.0, sell_through=0.5, storage_cost=1.0)
    result = InventoryAnalyzer().analyze(df)
    assert result.health_flag == "healthy"


def test_flag_overstock_risk() -> None:
    """days_of_supply > 180 → 'overstock_risk'."""
    df = _make_inventory_df(available=500, days=181.0, sell_through=0.2, storage_cost=5.0)
    result = InventoryAnalyzer().analyze(df)
    assert result.health_flag == "overstock_risk"


def test_empty_dataframe_raises() -> None:
    """InsufficientDataError raised for empty DataFrame."""
    with pytest.raises(InsufficientDataError):
        InventoryAnalyzer().analyze(pd.DataFrame())
