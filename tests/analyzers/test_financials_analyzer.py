"""Tests for FinancialsAnalyzer."""

import pandas as pd
import pytest

from src.analyzers.financials_analyzer import FinancialsAnalyzer
from src.exceptions import InsufficientDataError
from src.models.insights import FinancialsInsights


def test_returns_financials_insights(transaction_df: pd.DataFrame) -> None:
    """Analyzer returns a FinancialsInsights instance."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    assert isinstance(result, FinancialsInsights)


def test_total_gross_revenue(transaction_df: pd.DataFrame) -> None:
    """Gross revenue sums product sales across all Order rows: 143.70."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    assert result.total_gross_revenue == pytest.approx(143.70, rel=1e-4)


def test_total_fba_fees(transaction_df: pd.DataFrame) -> None:
    """FBA fees are the absolute value of negative fba fees column sum."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    assert result.total_fba_fees == pytest.approx(26.76, rel=1e-4)


def test_total_referral_fees(transaction_df: pd.DataFrame) -> None:
    """Referral fees are the absolute value of negative selling fees column sum."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    assert result.total_referral_fees == pytest.approx(15.06, rel=1e-4)


def test_total_promotional_rebates(transaction_df: pd.DataFrame) -> None:
    """Promo rebates are absolute value of negative promotional rebates sum."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    assert result.total_promotional_rebates == pytest.approx(25.16, rel=1e-4)


def test_net_revenue(transaction_df: pd.DataFrame) -> None:
    """Net revenue = gross - fba_fees - referral_fees - promo_rebates."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    expected_net = 143.70 - 26.76 - 15.06 - 25.16
    assert result.net_revenue == pytest.approx(expected_net, rel=1e-4)


def test_net_margin_pct(transaction_df: pd.DataFrame) -> None:
    """Net margin = net_revenue / gross_revenue * 100."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    expected_net = 143.70 - 26.76 - 15.06 - 25.16
    expected_margin = expected_net / 143.70 * 100
    assert result.net_margin_pct == pytest.approx(expected_margin, rel=1e-4)


def test_total_units_sold(transaction_df: pd.DataFrame) -> None:
    """Total units: 1 + 1 + 2 + 1 + 1 = 6."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    assert result.total_units_sold == 6


def test_average_net_revenue_per_unit(transaction_df: pd.DataFrame) -> None:
    """Average per unit = net_revenue / 6."""
    result = FinancialsAnalyzer().analyze(transaction_df)
    expected_net = 143.70 - 26.76 - 15.06 - 25.16
    assert result.average_net_revenue_per_unit == pytest.approx(expected_net / 6, rel=1e-4)


def test_empty_dataframe_raises() -> None:
    """InsufficientDataError raised for empty DataFrame."""
    with pytest.raises(InsufficientDataError):
        FinancialsAnalyzer().analyze(pd.DataFrame())


def test_zero_gross_revenue_raises() -> None:
    """InsufficientDataError raised when gross revenue is zero."""
    df = pd.DataFrame({
        "product sales": [0.0],
        "fba fees": [0.0],
        "selling fees": [0.0],
        "promotional rebates": [0.0],
        "quantity": [0],
    })
    with pytest.raises(InsufficientDataError):
        FinancialsAnalyzer().analyze(df)
