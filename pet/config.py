"""Tiny JSON settings file stored in the user's home directory."""

import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".desktop_pet_config.json"

DEFAULTS = {
    "skin": "cat",
    "speed_multiplier": 1.0,
}


def load():
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text())
            merged = DEFAULTS.copy()
            merged.update(data)
            return merged
        except Exception:
            pass
    return DEFAULTS.copy()


def save(cfg):
    try:
        CONFIG_PATH.write_text(json.dumps(cfg, indent=2))
    except Exception:
        pass  # settings are a nice-to-have, never crash the app over them
