"""Shared setup: make the repo root (app modules) and scrapers/ importable, the way the app and scripts run."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for path in (ROOT, ROOT / "scrapers"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
