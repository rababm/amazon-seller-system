"""Tests for InventoryLoader."""

import pandas as pd
import pytest

from src.exceptions import EmptyDataError, MissingColumnError
from src.loaders.inventory_loader import InventoryLoader


def test_happy_path(inventory_df: pd.DataFrame) -> None:
    """Fixture loads with correct shape and numeric dtypes."""
    assert not inventory_df.empty
    assert pd.api.types.is_numeric_dtype(inventory_df["available"])
    assert pd.api.types.is_numeric_dtype(inventory_df["days-of-supply"])
    assert inventory_df["sell-through"].dtype == float
    assert inventory_df["estimated-storage-cost-next-month"].dtype == float


def test_available_value(inventory_df: pd.DataFrame) -> None:
    """Available units match the fixture value of 81."""
    assert inventory_df["available"].iloc[0] == pytest.approx(81.0)


def test_days_of_supply_value(inventory_df: pd.DataFrame) -> None:
    """Days of supply matches fixture value of 61."""
    assert inventory_df["days-of-supply"].iloc[0] == pytest.approx(61.0)


def test_sell_through_value(inventory_df: pd.DataFrame) -> None:
    """Sell-through matches fixture value of 1.14."""
    assert inventory_df["sell-through"].iloc[0] == pytest.approx(1.14)


def test_storage_cost_value(inventory_df: pd.DataFrame) -> None:
    """Estimated storage cost matches fixture value of 0.92."""
    assert inventory_df["estimated-storage-cost-next-month"].iloc[0] == pytest.approx(0.92)


def test_missing_column_raises(tmp_path) -> None:
    """MissingColumnError raised when required column is absent."""
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text('"snapshot-date","sku"\n"2026-05-08","82-sku"\n')
    with pytest.raises(MissingColumnError) as exc_info:
        InventoryLoader().load(bad_csv)
    assert "available" in str(exc_info.value)


def test_empty_file_raises(tmp_path) -> None:
    """EmptyDataError raised when CSV has no data rows."""
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text(
        '"snapshot-date","sku","fnsku","asin","product-name","condition",'
        '"available","days-of-supply","sell-through","estimated-storage-cost-next-month"\n'
    )
    with pytest.raises(EmptyDataError):
        InventoryLoader().load(empty_csv)
