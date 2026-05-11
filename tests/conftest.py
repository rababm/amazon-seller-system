"""Shared pytest fixtures for all test modules."""

from pathlib import Path

import pandas as pd
import pytest

from src.loaders.business_loader import BusinessLoader
from src.loaders.campaign_loader import CampaignLoader
from src.loaders.inventory_loader import InventoryLoader
from src.loaders.placement_loader import PlacementLoader
from src.loaders.search_term_loader import SearchTermLoader
from src.loaders.targeting_loader import TargetingLoader
from src.loaders.transaction_loader import TransactionLoader


@pytest.fixture
def fixtures_dir() -> Path:
    """Return the absolute path to the tests/fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def business_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned business report DataFrame from the sample fixture."""
    return BusinessLoader().load(fixtures_dir / "business_sample.csv")


@pytest.fixture
def campaign_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned campaign DataFrame from the sample fixture."""
    return CampaignLoader().load(fixtures_dir / "campaign_sample.csv")


@pytest.fixture
def search_term_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned search term DataFrame from the sample fixture."""
    return SearchTermLoader().load(fixtures_dir / "search_term_sample.csv")


@pytest.fixture
def targeting_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned targeting DataFrame from the sample fixture."""
    return TargetingLoader().load(fixtures_dir / "targeting_sample.csv")


@pytest.fixture
def placement_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned placement DataFrame from the sample fixture."""
    return PlacementLoader().load(fixtures_dir / "placement_sample.csv")


@pytest.fixture
def inventory_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned inventory DataFrame from the sample fixture."""
    return InventoryLoader().load(fixtures_dir / "inventory_sample.csv")


@pytest.fixture
def transaction_df(fixtures_dir: Path) -> pd.DataFrame:
    """Loaded and cleaned transaction DataFrame (Order rows only) from the sample fixture."""
    return TransactionLoader().load(fixtures_dir / "transaction_sample.csv")
