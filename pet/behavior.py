"""Random walk, screen bounds, and landing helpers."""

from __future__ import annotations

import random

from PySide6.QtCore import QRect


def work_area(screen) -> QRect:
    return screen.availableGeometry()


def dock_y(screen, window_height: int) -> int:
    geo = work_area(screen)
    return geo.bottom() - window_height + 1


def clamp_x(screen, x: int, window_width: int) -> int:
    geo = work_area(screen)
    left = geo.left()
    right = geo.right() - window_width
    return max(left, min(right, x))


def pick_walk_direction(screen, x: int, window_width: int) -> int:
    geo = work_area(screen)
    left = geo.left()
    right = geo.right() - window_width
    margin = 40
    if x <= left + margin:
        return 1
    if x >= right - margin:
        return -1
    return random.choice([-1, 1])


def random_walk_interval_ms() -> int:
    return random.randint(15_000, 30_000)
