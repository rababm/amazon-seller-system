"""Analyzer for transaction-level financial metrics."""

import pandas as pd

from src.analyzers.base_analyzer import BaseAnalyzer
from src.exceptions import InsufficientDataError
from src.models.insights import FinancialsInsights


class FinancialsAnalyzer(BaseAnalyzer):
    """Compute gross revenue, fee breakdown, net revenue, and margin.

    Operates on the Order-only transaction DataFrame produced by
    :class:`~ulili_intelligence.loaders.transaction_loader.TransactionLoader`.
    All fee columns are stored as negative numbers; this analyzer converts
    them to absolute values before computing net revenue.
    """

    def analyze(self, dataframe: pd.DataFrame) -> FinancialsInsights:
        """Compute financial metrics from the Order transaction rows.

        Args:
            dataframe: Cleaned transaction DataFrame containing only Order rows.

        Returns:
            :class:`~ulili_intelligence.models.insights.FinancialsInsights`.

        Raises:
            InsufficientDataError: When the DataFrame is empty or gross revenue is zero.
        """
        if dataframe.empty:
            raise InsufficientDataError("transaction DataFrame is empty")
        total_gross_revenue = float(dataframe["product sales"].sum())
        if total_gross_revenue == 0:
            raise InsufficientDataError("total gross revenue is zero; cannot compute margin")
        total_fba_fees = float(abs(dataframe["fba fees"].sum()))
        total_referral_fees = float(abs(dataframe["selling fees"].sum()))
        total_promotional_rebates = float(abs(dataframe["promotional rebates"].sum()))
        total_units_sold = int(dataframe["quantity"].sum())
        net_revenue = self._compute_net(
            total_gross_revenue, total_fba_fees, total_referral_fees, total_promotional_rebates
        )
        net_margin_pct = float(net_revenue / total_gross_revenue * 100)
        average_net_revenue_per_unit = self._average_per_unit(net_revenue, total_units_sold)
        return FinancialsInsights(
            total_gross_revenue=total_gross_revenue,
            total_fba_fees=total_fba_fees,
            total_referral_fees=total_referral_fees,
            total_promotional_rebates=total_promotional_rebates,
            net_revenue=net_revenue,
            net_margin_pct=net_margin_pct,
            total_units_sold=total_units_sold,
            average_net_revenue_per_unit=average_net_revenue_per_unit,
        )

    def _compute_net(
        self,
        gross: float,
        fba_fees: float,
        referral_fees: float,
        promo_rebates: float,
    ) -> float:
        """Return net revenue after deducting all fees and rebates.

        Args:
            gross: Total gross product sales.
            fba_fees: Absolute FBA fulfilment fees.
            referral_fees: Absolute referral/selling fees.
            promo_rebates: Absolute promotional rebate costs.

        Returns:
            Net revenue as a float.
        """
        return gross - fba_fees - referral_fees - promo_rebates

    def _average_per_unit(self, net_revenue: float, total_units: int) -> float:
        """Return net revenue per unit sold, or 0.0 when units are zero.

        Args:
            net_revenue: Total net revenue.
            total_units: Total units sold.

        Returns:
            Average net revenue per unit.
        """
        if total_units == 0:
            return 0.0
        return net_revenue / total_units
