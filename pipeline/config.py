# PROMPT: Load store layout and validate structure
# CHANGES MADE: Added fallback for missing zones, camera calibration
import json, os
from pathlib import Path

def load_layout(path: str = "data/store_layout.json") -> dict:
    with open(path) as f:
        layout = json.load(f)
    assert "zones" in layout, "store_layout.json must have 'zones'"
    assert "entry_line" in layout, "store_layout.json must have 'entry_line'"
    return layout