"""Tests for BusinessLoader."""

import pandas as pd
import pytest

from src.exceptions import EmptyDataError, MissingColumnError
from src.loaders.business_loader import BusinessLoader


def test_happy_path(business_df: pd.DataFrame) -> None:
    """Fixture loads with correct shape and numeric dtypes."""
    assert not business_df.empty
    assert pd.api.types.is_numeric_dtype(business_df["Sessions – Total"])
    assert pd.api.types.is_numeric_dtype(business_df["Units ordered"])
    assert business_df["Ordered Product Sales"].dtype == float


def test_sessions_sum(business_df: pd.DataFrame) -> None:
    """Total sessions across fixture rows equals 300."""
    assert business_df["Sessions – Total"].sum() == pytest.approx(300.0)


def test_units_sum(business_df: pd.DataFrame) -> None:
    """Total units ordered across fixture rows equals 35."""
    assert business_df["Units ordered"].sum() == pytest.approx(35.0)


def test_ordered_product_sales_cleaned(business_df: pd.DataFrame) -> None:
    """Dollar signs and commas are stripped; values are numeric."""
    assert business_df["Ordered Product Sales"].sum() == pytest.approx(725.0)


def test_missing_column_raises(fixtures_dir, tmp_path) -> None:
    """MissingColumnError is raised when a required column is absent."""
    bad_csv = tmp_path / "bad_business.csv"
    bad_csv.write_text("(Parent) ASIN,(Child) ASIN,Title\nB001,B001,Test\n")
    with pytest.raises(MissingColumnError) as exc_info:
        BusinessLoader().load(bad_csv)
    assert "Sessions – Total" in str(exc_info.value)


def test_empty_file_raises(tmp_path) -> None:
    """EmptyDataError is raised when the CSV has no data rows."""
    empty_csv = tmp_path / "empty_business.csv"
    empty_csv.write_text(
        "(Parent) ASIN,(Child) ASIN,Title,Sessions – Total,"
        "Page views – Total,Units ordered,Ordered Product Sales\n"
    )
    with pytest.raises(EmptyDataError):
        BusinessLoader().load(empty_csv)
