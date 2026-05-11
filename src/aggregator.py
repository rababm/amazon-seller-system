"""Pure assembly of all analyzer outputs into a single AllInsights dataclass."""

from src.models.insights import (
    AdsInsights,
    AllInsights,
    FinancialsInsights,
    InventoryInsights,
    TrafficInsights,
)


class Aggregator:
    """Combine four domain insight objects into one :class:`AllInsights` container.

    This class contains no business logic.  Its sole responsibility is to
    accept one instance of each insight dataclass and return the combined
    :class:`~ulili_intelligence.models.insights.AllInsights`.
    """

    def aggregate(
        self,
        traffic: TrafficInsights,
        ads: AdsInsights,
        inventory: InventoryInsights,
        financials: FinancialsInsights,
    ) -> AllInsights:
        """Assemble all four insight objects into an AllInsights dataclass.

        Args:
            traffic: Output from :class:`~ulili_intelligence.analyzers.traffic_analyzer.TrafficAnalyzer`.
            ads: Output from :class:`~ulili_intelligence.analyzers.ads_analyzer.AdsAnalyzer`.
            inventory: Output from :class:`~ulili_intelligence.analyzers.inventory_analyzer.InventoryAnalyzer`.
            financials: Output from :class:`~ulili_intelligence.analyzers.financials_analyzer.FinancialsAnalyzer`.

        Returns:
            A fully populated :class:`~ulili_intelligence.models.insights.AllInsights`.
        """
        return AllInsights(
            traffic=traffic,
            ads=ads,
            inventory=inventory,
            financials=financials,
        )
