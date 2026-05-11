"""Typed dataclasses representing the output of each analyzer."""

from dataclasses import dataclass, field


@dataclass
class TrafficInsights:
    """Aggregated traffic metrics from the business report."""

    total_sessions: int
    total_page_views: int
    conversion_rate: float
    conversion_rate_flag: str  # "healthy" | "warning" | "critical"


@dataclass
class TopSearchTerm:
    """A single search term entry for ads insights lists."""

    search_term: str
    impressions: int
    clicks: int
    spend: float
    purchases: float
    roas: float


@dataclass
class WastedSpendTerm:
    """A search term with spend but zero purchases."""

    search_term: str
    impressions: int
    clicks: int
    spend: float


@dataclass
class PlacementBreakdown:
    """ROAS and spend aggregated by placement classification."""

    placement_classification: str
    spend: float
    roas: float


@dataclass
class AdsInsights:
    """Aggregated advertising metrics from search term and placement reports."""

    total_spend: float
    total_ad_sales: float
    overall_acos: float
    overall_roas: float
    top_converting_search_terms: list[TopSearchTerm] = field(default_factory=list)
    top_wasted_spend_terms: list[WastedSpendTerm] = field(default_factory=list)
    placement_breakdown: list[PlacementBreakdown] = field(default_factory=list)


@dataclass
class InventoryInsights:
    """FBA inventory health metrics."""

    available_units: int
    days_of_supply: float
    sell_through_rate: float
    estimated_storage_cost_next_month: float
    health_flag: str  # "restock_urgent" | "restock_soon" | "healthy" | "overstock_risk"


@dataclass
class FinancialsInsights:
    """Revenue and fee breakdown from transaction data."""

    total_gross_revenue: float
    total_fba_fees: float
    total_referral_fees: float
    total_promotional_rebates: float
    net_revenue: float
    net_margin_pct: float
    total_units_sold: int
    average_net_revenue_per_unit: float


@dataclass
class AllInsights:
    """Container for the complete set of analyzer outputs."""

    traffic: TrafficInsights
    ads: AdsInsights
    inventory: InventoryInsights
    financials: FinancialsInsights
