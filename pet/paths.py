"""Resolve asset paths for dev and PyInstaller bundles."""

from __future__ import annotations

import sys
from pathlib import Path


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def assets_dir() -> Path:
    """Prefer external assets next to exe so users can swap sprites without rebuild."""
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        external = exe_dir / "assets"
        if external.is_dir() and (external / "manifest.json").exists():
            return external
        return Path(sys._MEIPASS) / "assets"
    return project_root() / "assets"


def manifest_path() -> Path:
    return assets_dir() / "manifest.json"


def sprites_dir() -> Path:
    return assets_dir() / "sprites"
