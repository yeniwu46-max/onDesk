"""Load manifest and play sprite frame animations."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QPixmap

from pet.paths import manifest_path, sprites_dir


@dataclass
class StateConfig:
    name: str
    frames: list[Path]
    fps: int
    loop: bool


class SpriteManifest:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or manifest_path()
        self.display_scale = 1.0
        self.fps_multiplier = 1.0
        self.walk_pixels_per_frame = 3
        self.pixel_art = False
        self.states: dict[str, StateConfig] = {}
        self.reload()

    def reload(self) -> None:
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.display_scale = float(data.get("display_scale", 1.0))
        self.walk_pixels_per_frame = int(data.get("walk_pixels_per_frame", 3))
        self.pixel_art = bool(data.get("pixel_art", False))
        root = sprites_dir()
        self.states.clear()
        for name, cfg in data.get("states", {}).items():
            frames = [root / rel for rel in cfg["frames"]]
            missing = [f for f in frames if not f.exists()]
            if missing:
                raise FileNotFoundError(
                    f"State '{name}' missing frames: " + ", ".join(str(m) for m in missing)
                )
            self.states[name] = StateConfig(
                name=name,
                frames=frames,
                fps=int(cfg.get("fps", 8)),
                loop=bool(cfg.get("loop", True)),
            )

    def has_state(self, name: str) -> bool:
        return name in self.states

    def set_display_scale(self, scale: float) -> None:
        self.display_scale = max(0.25, min(3.0, scale))

    def set_fps_multiplier(self, mult: float) -> None:
        self.fps_multiplier = max(0.25, min(4.0, mult))


class SpritePlayer(QObject):
    frame_changed = Signal(QPixmap)
    state_finished = Signal(str)

    def __init__(self, manifest: SpriteManifest | None = None) -> None:
        super().__init__()
        self.manifest = manifest or SpriteManifest()
        self._state = "idle"
        self._index = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

    @property
    def state(self) -> str:
        return self._state

    def set_state(self, name: str, *, restart: bool = True) -> None:
        if name not in self.manifest.states:
            raise KeyError(f"Unknown state: {name}")
        if self._state == name and self._timer.isActive() and not restart:
            return
        self._state = name
        if restart:
            self._index = 0
        self._restart_timer()
        self._emit_current()

    def _config(self) -> StateConfig:
        return self.manifest.states[self._state]

    def _effective_fps(self) -> int:
        cfg = self._config()
        mult = self.manifest.fps_multiplier
        return max(1, int(cfg.fps * mult))

    def _restart_timer(self) -> None:
        interval = max(1, int(1000 / self._effective_fps()))
        self._timer.start(interval)

    def refresh_timing(self) -> None:
        """Re-apply fps after multiplier change without resetting frame index."""
        if self._timer.isActive():
            self._restart_timer()

    def _on_tick(self) -> None:
        cfg = self._config()
        self._index += 1
        if self._index >= len(cfg.frames):
            if cfg.loop:
                self._index = 0
            else:
                self._index = len(cfg.frames) - 1
                self._timer.stop()
                self.state_finished.emit(self._state)
                self._emit_current()
                return
        self._emit_current()

    def _scale_pixmap(self, pix: QPixmap) -> QPixmap:
        scale = self.manifest.display_scale
        if scale == 1.0:
            return pix
        w = max(1, int(pix.width() * scale))
        h = max(1, int(pix.height() * scale))
        mode = (
            Qt.TransformationMode.FastTransformation
            if self.manifest.pixel_art
            else Qt.TransformationMode.SmoothTransformation
        )
        return pix.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, mode)

    def _emit_current(self) -> None:
        cfg = self._config()
        path = cfg.frames[self._index]
        pix = self._scale_pixmap(QPixmap(str(path)))
        self.frame_changed.emit(pix)

    def current_pixmap(self) -> QPixmap:
        cfg = self._config()
        path = cfg.frames[self._index]
        return self._scale_pixmap(QPixmap(str(path)))

    def stop(self) -> None:
        self._timer.stop()

    def start(self) -> None:
        self._restart_timer()
