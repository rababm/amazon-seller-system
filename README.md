# Ulili Amazon Seller Intelligence

Analyzes Amazon seller data for one ASIN and generates a prioritized action report using the Claude API.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
```

Place the seven CSV files in the `data/` directory (see `config.py` for expected file names).

## Run

```bash
python main.py
```

The report is saved to `output/YYYY-MM-DD_ulili_action_report.md`.

## Test

```bash
pytest --cov=ulili_intelligence tests/
```

## Project Structure

```
ulili_intelligence/     # Python package
├── config.py           # All paths, constants, thresholds
├── exceptions.py       # Custom exception hierarchy
├── aggregator.py       # Pure assembly of AllInsights
├── report_generator.py # Claude API call and report saving
├── loaders/            # One loader per CSV file
├── analyzers/          # One analyzer per domain
└── models/             # Typed dataclasses for all outputs
tests/
├── fixtures/           # Sample CSVs exercising every threshold
├── loaders/            # Loader tests
├── analyzers/          # Analyzer tests
└── test_aggregator.py
```
