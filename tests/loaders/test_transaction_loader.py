"""Tests for TransactionLoader."""

import pandas as pd
import pytest

from src.exceptions import EmptyDataError, MissingColumnError
from src.loaders.transaction_loader import TransactionLoader


def test_happy_path(transaction_df: pd.DataFrame) -> None:
    """Fixture loads only Order rows with numeric monetary columns."""
    assert not transaction_df.empty
    assert (transaction_df["type"] == "Order").all()
    assert transaction_df["product sales"].dtype == float
    assert transaction_df["fba fees"].dtype == float


def test_order_row_count(transaction_df: pd.DataFrame) -> None:
    """Exactly five Order rows are loaded from the fixture."""
    assert len(transaction_df) == 5


def test_non_order_rows_excluded(transaction_df: pd.DataFrame) -> None:
    """Non-Order rows (FBA Inventory Fee, Service Fee, Transfer) are excluded."""
    assert "FBA Inventory Fee" not in transaction_df["type"].values
    assert "Service Fee" not in transaction_df["type"].values
    assert "Transfer" not in transaction_df["type"].values


def test_gross_revenue_sum(transaction_df: pd.DataFrame) -> None:
    """Product sales sum matches the fixture total of 143.70."""
    assert transaction_df["product sales"].sum() == pytest.approx(143.70)


def test_metadata_rows_skipped(fixtures_dir) -> None:
    """The loader skips metadata rows so no row contains the metadata string."""
    df = TransactionLoader().load(fixtures_dir / "transaction_sample.csv")
    assert "date/time" in df.columns
    metadata_string = "Includes Amazon Marketplace"
    assert not df["type"].astype(str).str.contains(metadata_string).any()


def test_missing_column_raises(tmp_path) -> None:
    """MissingColumnError raised when a required column is absent."""
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text('"date/time","settlement id","type"\n"Jan 1",s1,"Order"\n')
    with pytest.raises(MissingColumnError) as exc_info:
        TransactionLoader().load(bad_csv)
    assert "product sales" in str(exc_info.value)


def test_empty_after_order_filter_raises(tmp_path) -> None:
    """EmptyDataError raised when no Order rows exist in the file."""
    no_orders = tmp_path / "no_orders.csv"
    header = (
        '"date/time","settlement id","type","order id","sku","description","quantity",'
        '"marketplace","fulfillment","order city","order state","order postal",'
        '"tax collection model","product sales","product sales tax","shipping credits",'
        '"shipping credits tax","gift wrap credits","gift wrap credits tax",'
        '"Regulatory fee","Tax on regulatory fee","promotional rebates",'
        '"promotional rebates tax","marketplace withheld tax","selling fees",'
        '"fba fees","other transaction fees","other","total",'
        '"Transaction status","Transaction Release Date"\n'
    )
    no_orders.write_text(
        header
        + '"Jan 1, 2025","s1","Transfer","","","","","","","","","","","0","0","0","0","0","0","0","0","0","0","0","0","0","0","-10.00","-10.00","Released","Jan 1, 2025"\n'
    )
    with pytest.raises(EmptyDataError):
        TransactionLoader().load(no_orders)
