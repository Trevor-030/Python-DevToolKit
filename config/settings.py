"""
config/settings.py - Persistent settings manager
"""
import json
import os
from pathlib import Path

DEFAULT_SETTINGS = {
    "theme": "dark",
    "color_theme": "blue",
    "font_size": 13,
    "sidebar_width": 220,
    "last_tool": "JSON Formatter",
    "favorites": [],
    "window_geometry": "1200x750",
    "code_font": "Courier New",
}

SETTINGS_PATH = Path.home() / ".devtoolbox" / "settings.json"


def load_settings() -> dict:
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if SETTINGS_PATH.exists():
        try:
            with open(SETTINGS_PATH, "r") as f:
                data = json.load(f)
                # Merge with defaults so new keys always exist
                return {**DEFAULT_SETTINGS, **data}
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict):
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(SETTINGS_PATH, "w") as f:
        json.dump(settings, f, indent=2)
