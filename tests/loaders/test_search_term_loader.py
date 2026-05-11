"""Tests for SearchTermLoader."""

import logging

import pandas as pd
import pytest

from src.exceptions import EmptyDataError, MissingColumnError
from src.loaders.search_term_loader import SearchTermLoader


def test_happy_path(search_term_df: pd.DataFrame) -> None:
    """Fixture loads with correct shape and numeric dtypes."""
    assert not search_term_df.empty
    assert search_term_df["Total cost"].dtype == float
    assert pd.api.types.is_numeric_dtype(search_term_df["Purchases"])
    assert search_term_df["ROAS"].dtype == float


def test_usd_rows_excluded(search_term_df: pd.DataFrame) -> None:
    """USD rows are filtered out; only CAD rows remain."""
    assert (search_term_df["Budget currency"] == "CAD").all()


def test_row_count_after_filter(fixtures_dir) -> None:
    """Seven CAD rows remain after filtering one USD row."""
    df = SearchTermLoader().load(fixtures_dir / "search_term_sample.csv")
    assert len(df) == 7


def test_usd_logged(fixtures_dir, caplog) -> None:
    """A warning is logged for each skipped USD row."""
    with caplog.at_level(logging.WARNING):
        SearchTermLoader().load(fixtures_dir / "search_term_sample.csv")
    usd_warnings = [r for r in caplog.records if "USD" in r.message]
    assert len(usd_warnings) == 1


def test_missing_column_raises(tmp_path) -> None:
    """MissingColumnError raised when required column is absent."""
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Budget currency,Campaign name\nCAD,test\n")
    with pytest.raises(MissingColumnError) as exc_info:
        SearchTermLoader().load(bad_csv)
    assert "Search term" in str(exc_info.value)


def test_empty_after_filter_raises(tmp_path) -> None:
    """EmptyDataError raised when no CAD rows exist."""
    usd_only = tmp_path / "usd_only.csv"
    header = (
        "Budget currency,Date range,Advertiser account ID,Advertiser account name,"
        "Portfolio ID,Portfolio name,Campaign ID,Campaign name,Ad group ID,Ad group name,"
        "Search term,Impressions,Clicks,CTR,Total cost,Purchases,Sales,Units sold,"
        "Cost per purchase,Purchase rate,ROAS,Purchases (promoted),Sales (promoted),"
        "Units sold (promoted),Cost per purchase (promoted),Purchase rate (promoted),"
        "ROAS (promoted),Purchases (halo),Sales (halo),Units sold (halo),"
        "Purchases (new to brand),Sales (new to brand),Units sold (new to brand),"
        "Cost per purchase (new to brand),Purchase rate (new to brand),"
        "ROAS (new to brand),Detail page views,Cost per detail page view,Detail page view rate\n"
    )
    usd_only.write_text(header + "USD,range,acc,,,-1,,c,,-1,,ag,,glove,100,5,5%,10.0,1,25.0,1,10,,,,,,,,,,,,,,,,,,\n")
    with pytest.raises(EmptyDataError):
        SearchTermLoader().load(usd_only)
