"""Analyzer for business report traffic metrics."""

import pandas as pd

from src.analyzers.base_analyzer import BaseAnalyzer
from src.config import CVR_CRITICAL_THRESHOLD, CVR_WARNING_THRESHOLD
from src.exceptions import InsufficientDataError
from src.models.insights import TrafficInsights


class TrafficAnalyzer(BaseAnalyzer):
    """Compute session, page-view, and conversion-rate metrics.

    Reads ``Sessions – Total``, ``Page views – Total``, and ``Units ordered``
    from the business report DataFrame.
    """

    def analyze(self, dataframe: pd.DataFrame) -> TrafficInsights:
        """Compute traffic metrics and conversion rate flag.

        Args:
            dataframe: Cleaned business report DataFrame.

        Returns:
            :class:`~ulili_intelligence.models.insights.TrafficInsights` with
            aggregated metrics and a CVR health flag.

        Raises:
            InsufficientDataError: When the DataFrame is empty or sessions are zero.
        """
        if dataframe.empty:
            raise InsufficientDataError("business report DataFrame is empty")
        total_sessions = int(dataframe["Sessions – Total"].sum())
        if total_sessions == 0:
            raise InsufficientDataError("total sessions is zero; cannot compute CVR")
        total_page_views = int(dataframe["Page views – Total"].sum())
        total_units = dataframe["Units ordered"].sum()
        conversion_rate = float(total_units / total_sessions * 100)
        return TrafficInsights(
            total_sessions=total_sessions,
            total_page_views=total_page_views,
            conversion_rate=conversion_rate,
            conversion_rate_flag=self._cvr_flag(conversion_rate),
        )

    def _cvr_flag(self, conversion_rate: float) -> str:
        """Return the CVR health flag for *conversion_rate*.

        Args:
            conversion_rate: Conversion rate expressed as a percentage.

        Returns:
            ``"critical"``, ``"warning"``, or ``"healthy"``.
        """
        if conversion_rate < CVR_CRITICAL_THRESHOLD:
            return "critical"
        if conversion_rate <= CVR_WARNING_THRESHOLD:
            return "warning"
        return "healthy"
