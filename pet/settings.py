"""Persist user preferences (size, fps, sidebar hide)."""

from __future__ import annotations

import json
from pathlib import Path

from pet.paths import assets_dir

DEFAULTS = {
    "display_scale": 1.0,
    "fps_multiplier": 1.0,
    "hidden_side": None,
}


def settings_path() -> Path:
    return assets_dir() / "settings.json"


def load_settings() -> dict:
    path = settings_path()
    if not path.exists():
        return dict(DEFAULTS)
    data = json.loads(path.read_text(encoding="utf-8"))
    out = dict(DEFAULTS)
    out.update({k: data[k] for k in DEFAULTS if k in data})
    return out


def save_settings(data: dict) -> None:
    path = settings_path()
    merged = dict(DEFAULTS)
    merged.update(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
