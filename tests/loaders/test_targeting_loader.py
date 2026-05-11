"""Tests for TargetingLoader."""

import logging

import pandas as pd
import pytest

from src.exceptions import EmptyDataError, MissingColumnError
from src.loaders.targeting_loader import TargetingLoader


def test_happy_path(targeting_df: pd.DataFrame) -> None:
    """Fixture loads with correct shape and numeric dtypes."""
    assert not targeting_df.empty
    assert targeting_df["Total cost"].dtype == float
    assert pd.api.types.is_numeric_dtype(targeting_df["Purchases"])


def test_usd_rows_excluded(targeting_df: pd.DataFrame) -> None:
    """Only CAD rows remain after filtering."""
    assert (targeting_df["Budget currency"] == "CAD").all()


def test_row_count_after_filter(fixtures_dir) -> None:
    """Four CAD rows remain after filtering two USD rows."""
    df = TargetingLoader().load(fixtures_dir / "targeting_sample.csv")
    assert len(df) == 4


def test_usd_logged(fixtures_dir, caplog) -> None:
    """A warning is logged for each skipped USD row."""
    with caplog.at_level(logging.WARNING):
        TargetingLoader().load(fixtures_dir / "targeting_sample.csv")
    usd_warnings = [r for r in caplog.records if "USD" in r.message]
    assert len(usd_warnings) == 2


def test_missing_column_raises(tmp_path) -> None:
    """MissingColumnError raised when required column is absent."""
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Budget currency,Campaign name\nCAD,test\n")
    with pytest.raises(MissingColumnError) as exc_info:
        TargetingLoader().load(bad_csv)
    assert "Target value" in str(exc_info.value)


def test_empty_after_filter_raises(tmp_path) -> None:
    """EmptyDataError raised when no CAD rows exist after filtering."""
    usd_only = tmp_path / "usd_only.csv"
    header = (
        "Budget currency,Date range,Advertiser account ID,Advertiser account name,"
        "Portfolio ID,Portfolio name,Campaign ID,Campaign name,Ad group ID,Ad group name,"
        "Target value,Target match type,Impressions,Clicks,CTR,Total cost,Purchases,Sales,"
        "Units sold,Cost per purchase,Purchase rate,ROAS,Purchases (promoted),Sales (promoted),"
        "Units sold (promoted),Cost per purchase (promoted),Purchase rate (promoted),"
        "ROAS (promoted),Purchases (halo),Sales (halo),Units sold (halo),"
        "Purchases (new to brand),Sales (new to brand),Units sold (new to brand),"
        "Cost per purchase (new to brand),Purchase rate (new to brand),"
        "ROAS (new to brand),Detail page views,Cost per detail page view,Detail page view rate\n"
    )
    usd_only.write_text(header + "USD,r,acc,,,,-1,,c,,ag,,glove,EXACT,100,5,5%,10.0,1,25.0,1,10,,,,,,,,,,,,,,,,,,\n")
    with pytest.raises(EmptyDataError):
        TargetingLoader().load(usd_only)
