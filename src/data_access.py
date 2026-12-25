"""Locate local training data or aggregate assets for a public demo."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLEANED_CSV = ROOT / 'data/processed/superstore_cleaned.csv'
REPORT_PATH = ROOT / 'reports/insights.json'
OPTIONS_PATH = ROOT / 'reports/order_options.json'
