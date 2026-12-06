"""Project paths and settings."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
EXTERNAL = ROOT / "data" / "external"
CHARTS = ROOT / "outputs" / "charts"
REPORTS = ROOT / "outputs" / "reports"
PREDICTIONS = ROOT / "outputs" / "predictions"
MODELS = ROOT / "models" / "saved_models"
SETTINGS = json.loads((ROOT / "config" / "settings.json").read_text())
SERIES = ["District", "Market", "Variety", "Grade"]   # one comparable price series
SOURCE_NOTE = "Source: AGMARKNET via data.gov.in (GODL-India), public mirrors; see data/raw/manifest.json"
