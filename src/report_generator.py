"""Generate the prioritized action report using the Claude API."""

import dataclasses
import json
import logging
from datetime import date
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from src.config import CLAUDE_MODEL, CLAUDE_SYSTEM_PROMPT, OUTPUT_DIR
from src.models.insights import AllInsights

load_dotenv()

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Serialize insights to JSON, send to Claude, and save the markdown report.

    The API key is loaded from the ``ANTHROPIC_API_KEY`` environment variable
    via python-dotenv.
    """

    def generate(self, all_insights: AllInsights) -> Path:
        """Generate and save the action report from *all_insights*.

        Args:
            all_insights: Fully populated insights dataclass from the aggregator.

        Returns:
            The :class:`~pathlib.Path` where the markdown report was saved.
        """
        insights_json = self._serialize(all_insights)
        report_text = self._call_claude(insights_json)
        output_path = self._save_report(report_text)
        return output_path

    def _serialize(self, all_insights: AllInsights) -> str:
        """Convert *all_insights* to a compact JSON string.

        Args:
            all_insights: The insights dataclass to serialize.

        Returns:
            A JSON-encoded string representation of the insights.
        """
        return json.dumps(dataclasses.asdict(all_insights), indent=2)

    def _call_claude(self, insights_json: str) -> str:
        """Send *insights_json* to the Claude API and return the response text.

        Args:
            insights_json: JSON string representation of AllInsights.

        Returns:
            The text content of the Claude API response.
        """
        client = anthropic.Anthropic()
        logger.info("Calling Claude API (model=%s)", CLAUDE_MODEL)
        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=2048,
            system=CLAUDE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": insights_json}],
        )
        return message.content[0].text

    def _save_report(self, report_text: str) -> Path:
        """Write *report_text* to a dated markdown file in the output directory.

        Args:
            report_text: The markdown report returned by Claude.

        Returns:
            The path of the saved file.
        """
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        file_name = f"{date.today()}_ulili_action_report.md"
        output_path = OUTPUT_DIR / file_name
        output_path.write_text(report_text, encoding="utf-8")
        logger.info("Report saved to %s", output_path)
        return output_path
