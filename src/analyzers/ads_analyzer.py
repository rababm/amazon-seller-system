"""Analyzer for advertising performance metrics."""

import pandas as pd

from src.analyzers.base_analyzer import BaseAnalyzer
from src.config import TOP_TERMS_LIMIT
from src.exceptions import InsufficientDataError
from src.models.insights import (
    AdsInsights,
    PlacementBreakdown,
    TopSearchTerm,
    WastedSpendTerm,
)


class AdsAnalyzer(BaseAnalyzer):
    """Compute advertising spend, ACOS, ROAS, and term-level breakdowns.

    Requires two DataFrames: the search term report (for keyword analysis) and
    the placement report (for placement-level ROAS).  Pass them together via
    the ``analyze`` signature using a dict keyed ``"search_term"`` and
    ``"placement"``.
    """

    def analyze(self, dataframe: pd.DataFrame) -> AdsInsights:  # type: ignore[override]
        """Delegate to :meth:`analyze_combined`; not for direct use with one df."""
        raise NotImplementedError("Use analyze_combined(search_term_df, placement_df)")

    def analyze_combined(
        self,
        search_term_df: pd.DataFrame,
        placement_df: pd.DataFrame,
    ) -> AdsInsights:
        """Compute ads insights from search term and placement DataFrames.

        Args:
            search_term_df: Cleaned search term DataFrame (CAD rows only).
            placement_df: Cleaned placement DataFrame (CAD rows only).

        Returns:
            :class:`~ulili_intelligence.models.insights.AdsInsights`.

        Raises:
            InsufficientDataError: When both DataFrames are empty.
        """
        if search_term_df.empty and placement_df.empty:
            raise InsufficientDataError("both search term and placement DataFrames are empty")
        total_spend = float(search_term_df["Total cost"].sum())
        total_ad_sales = float(search_term_df["Sales"].sum())
        overall_acos = self._safe_acos(total_spend, total_ad_sales)
        overall_roas = self._safe_roas(total_ad_sales, total_spend)
        return AdsInsights(
            total_spend=total_spend,
            total_ad_sales=total_ad_sales,
            overall_acos=overall_acos,
            overall_roas=overall_roas,
            top_converting_search_terms=self._top_converting(search_term_df),
            top_wasted_spend_terms=self._top_wasted(search_term_df),
            placement_breakdown=self._placement_breakdown(placement_df),
        )

    def _safe_acos(self, spend: float, sales: float) -> float:
        if sales == 0:
            return 0.0
        return float(spend / sales * 100)

    def _safe_roas(self, sales: float, spend: float) -> float:
        if spend == 0:
            return 0.0
        return float(sales / spend)

    def _top_converting(self, dataframe: pd.DataFrame) -> list[TopSearchTerm]:
        """Return top 10 search terms by purchases, descending."""
        buying = dataframe[dataframe["Purchases"] > 0].copy()
        top = buying.nlargest(TOP_TERMS_LIMIT, "Purchases")
        return [
            TopSearchTerm(
                search_term=str(row["Search term"]),
                impressions=int(row["Impressions"]),
                clicks=int(row["Clicks"]),
                spend=float(row["Total cost"]),
                purchases=float(row["Purchases"]),
                roas=float(row["ROAS"]),
            )
            for _, row in top.iterrows()
        ]

    def _top_wasted(self, dataframe: pd.DataFrame) -> list[WastedSpendTerm]:
        """Return top 10 zero-purchase terms by spend, descending."""
        wasted = dataframe[(dataframe["Total cost"] > 0) & (dataframe["Purchases"] == 0)].copy()
        top = wasted.nlargest(TOP_TERMS_LIMIT, "Total cost")
        return [
            WastedSpendTerm(
                search_term=str(row["Search term"]),
                impressions=int(row["Impressions"]),
                clicks=int(row["Clicks"]),
                spend=float(row["Total cost"]),
            )
            for _, row in top.iterrows()
        ]

    def _placement_breakdown(self, dataframe: pd.DataFrame) -> list[PlacementBreakdown]:
        """Aggregate spend and compute ROAS per placement classification."""
        if dataframe.empty:
            return []
        grouped = (
            dataframe.groupby("Placement classification", as_index=False)
            .agg(total_spend=("Total cost", "sum"), total_sales=("Sales", "sum"))
        )
        result = []
        for _, row in grouped.iterrows():
            classification = str(row["Placement classification"])
            spend = float(row["total_spend"])
            sales = float(row["total_sales"])
            result.append(
                PlacementBreakdown(
                    placement_classification=classification,
                    spend=spend,
                    roas=self._safe_roas(sales, spend),
                )
            )
        return result
