"""Tests for CampaignLoader."""

import pandas as pd
import pytest

from src.exceptions import EmptyDataError, MissingColumnError
from src.loaders.campaign_loader import CampaignLoader


def test_happy_path(campaign_df: pd.DataFrame) -> None:
    """Fixture loads with correct shape and numeric dtypes."""
    assert not campaign_df.empty
    assert campaign_df["Total cost"].dtype == float
    assert campaign_df["Sales"].dtype == float
    assert campaign_df["ROAS"].dtype == float


def test_usd_rows_excluded(campaign_df: pd.DataFrame) -> None:
    """USD rows are filtered out; only CAD rows remain."""
    assert (campaign_df["Budget currency"] == "CAD").all()


def test_usd_row_count(fixtures_dir) -> None:
    """Four CAD rows remain after filtering one USD row from the fixture."""
    df = CampaignLoader().load(fixtures_dir / "campaign_sample.csv")
    assert len(df) == 4


def test_usd_logged(fixtures_dir, caplog) -> None:
    """A warning is logged for each skipped USD row."""
    import logging

    with caplog.at_level(logging.WARNING):
        CampaignLoader().load(fixtures_dir / "campaign_sample.csv")
    usd_warnings = [r for r in caplog.records if "USD" in r.message]
    assert len(usd_warnings) == 1


def test_missing_column_raises(tmp_path) -> None:
    """MissingColumnError is raised when a required column is absent."""
    bad_csv = tmp_path / "bad_campaign.csv"
    bad_csv.write_text("Budget currency,Campaign name\nCAD,test\n")
    with pytest.raises(MissingColumnError) as exc_info:
        CampaignLoader().load(bad_csv)
    assert "Impressions" in str(exc_info.value)


def test_empty_after_filter_raises(tmp_path) -> None:
    """EmptyDataError is raised when no CAD rows remain after filtering."""
    usd_only = tmp_path / "usd_campaign.csv"
    usd_only.write_text(
        "Date range,Advertiser account ID,Advertiser account name,Manager accounts,"
        "Ad product,Campaign ID,Campaign name,Global Campaign ID,Budget currency,"
        "Impressions,Viewable impressions,Clicks,CTR,Viewable CTR (vCTR),Total cost,"
        "Purchases,Purchases (new to brand),Cost per purchase,Cost per purchase (new to brand),"
        "Sales,Long-term sales,ROAS,Long-term ROAS\n"
        'Jan,acc1,ulili,,SP,c1,Test,,USD,100,0,5,5%,,10.0,1,,10.0,,50.0,,5.0,\n'
    )
    with pytest.raises(EmptyDataError):
        CampaignLoader().load(usd_only)
