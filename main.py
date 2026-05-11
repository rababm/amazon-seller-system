"""Entry point for the Ulili Amazon Seller Intelligence pipeline."""

import logging
import sys
from pathlib import Path

from src.aggregator import Aggregator
from src.analyzers.ads_analyzer import AdsAnalyzer
from src.analyzers.financials_analyzer import FinancialsAnalyzer
from src.analyzers.inventory_analyzer import InventoryAnalyzer
from src.analyzers.traffic_analyzer import TrafficAnalyzer
from src.config import (
    BUSINESS_FILE,
    CAMPAIGN_FILE,
    INVENTORY_FILE,
    PLACEMENT_FILE,
    SEARCH_TERM_FILE,
    TARGETING_FILE,
    TRANSACTION_FILE,
)
from src.loaders.business_loader import BusinessLoader
from src.loaders.campaign_loader import CampaignLoader
from src.loaders.inventory_loader import InventoryLoader
from src.loaders.placement_loader import PlacementLoader
from src.loaders.search_term_loader import SearchTermLoader
from src.loaders.targeting_loader import TargetingLoader
from src.loaders.transaction_loader import TransactionLoader
from src.report_generator import ReportGenerator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


def main() -> None:
    """Run the full Ulili Amazon Seller Intelligence pipeline.

    Steps:
        1. Load all seven CSVs using their respective loaders.
        2. Run all four analyzers.
        3. Aggregate into AllInsights.
        4. Generate and save the prioritized action report.
        5. Log the saved report path.
    """
    logger.info("Starting Ulili Amazon Seller Intelligence pipeline")

    logger.info("Loading CSV data files")
    business_df = BusinessLoader().load(BUSINESS_FILE)
    campaign_df = CampaignLoader().load(CAMPAIGN_FILE)
    search_term_df = SearchTermLoader().load(SEARCH_TERM_FILE)
    targeting_df = TargetingLoader().load(TARGETING_FILE)
    placement_df = PlacementLoader().load(PLACEMENT_FILE)
    inventory_df = InventoryLoader().load(INVENTORY_FILE)
    transaction_df = TransactionLoader().load(TRANSACTION_FILE)

    logger.info("Running analyzers")
    traffic_insights = TrafficAnalyzer().analyze(business_df)
    logger.info(
        "Traffic — sessions=%d, CVR=%.2f%%, flag=%s",
        traffic_insights.total_sessions,
        traffic_insights.conversion_rate,
        traffic_insights.conversion_rate_flag,
    )

    ads_insights = AdsAnalyzer().analyze_combined(search_term_df, placement_df)
    logger.info(
        "Ads — spend=%.2f, ACOS=%.2f%%, ROAS=%.2f",
        ads_insights.total_spend,
        ads_insights.overall_acos,
        ads_insights.overall_roas,
    )

    inventory_insights = InventoryAnalyzer().analyze(inventory_df)
    logger.info(
        "Inventory — available=%d, days_of_supply=%.1f, flag=%s",
        inventory_insights.available_units,
        inventory_insights.days_of_supply,
        inventory_insights.health_flag,
    )

    financials_insights = FinancialsAnalyzer().analyze(transaction_df)
    logger.info(
        "Financials — gross=%.2f, net=%.2f, margin=%.1f%%, units=%d",
        financials_insights.total_gross_revenue,
        financials_insights.net_revenue,
        financials_insights.net_margin_pct,
        financials_insights.total_units_sold,
    )

    logger.info("Aggregating insights")
    all_insights = Aggregator().aggregate(
        traffic_insights, ads_insights, inventory_insights, financials_insights
    )

    logger.info("Generating action report via Claude API")
    report_path = ReportGenerator().generate(all_insights)
    logger.info("Report saved to: %s", report_path)

    _ = targeting_df


if __name__ == "__main__":
    main()
