"""Central configuration: all paths, file names, thresholds, and constants."""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

BUSINESS_FILE = DATA_DIR / "BusinessReport-5-08-26.csv"
CAMPAIGN_FILE = DATA_DIR / "Campaign_-_05_08_2026T17_08_58.csv"
SEARCH_TERM_FILE = DATA_DIR / "Search_term_-_05_10_2026T10_04_48.csv"
TARGETING_FILE = DATA_DIR / "Targeting_-_05_10_2026T10_07_17.csv"
PLACEMENT_FILE = DATA_DIR / "Placement_-_05_10_2026T10_06_29.csv"
INVENTORY_FILE = DATA_DIR / "FBA_inventory.csv"
TRANSACTION_FILE = DATA_DIR / "2025Jan1-2026May7CustomTransaction.csv"

# ---------------------------------------------------------------------------
# Currency
# ---------------------------------------------------------------------------
EXPECTED_CURRENCY = "CAD"
CURRENCY_COLUMN = "Budget currency"

# ---------------------------------------------------------------------------
# Traffic thresholds (conversion rate %)
# ---------------------------------------------------------------------------
CVR_CRITICAL_THRESHOLD = 10.0
CVR_WARNING_THRESHOLD = 15.0

# ---------------------------------------------------------------------------
# Inventory thresholds (days of supply)
# ---------------------------------------------------------------------------
INVENTORY_RESTOCK_URGENT_DAYS = 30
INVENTORY_RESTOCK_SOON_DAYS = 60
INVENTORY_HEALTHY_MAX_DAYS = 180

# ---------------------------------------------------------------------------
# Ads
# ---------------------------------------------------------------------------
TOP_TERMS_LIMIT = 10

# ---------------------------------------------------------------------------
# Claude API
# ---------------------------------------------------------------------------
CLAUDE_MODEL = "claude-sonnet-4-5"
CLAUDE_SYSTEM_PROMPT = (
    "You are an Amazon seller analyst. Based on the following performance data "
    "for one product, identify the top 3 problems ranked by revenue impact. "
    "For each problem state: what the problem is, why it matters financially, "
    "and one concrete action to fix it. Be direct and specific. No fluff."
)

# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------
TRANSACTION_HEADER_START = "date/time"
TRANSACTION_ORDER_TYPE = "Order"
