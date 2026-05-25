"""Remove checkerboard/white background without eating skin or colored pixels."""

from __future__ import annotations

from collections import deque

from PIL import Image


def _color_dist(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def _sample_corner_colors(img: Image.Image, patch: int = 12) -> list[tuple[int, int, int]]:
    img = img.convert("RGB")
    w, h = img.size
    corners = [
        (0, 0),
        (w - patch, 0),
        (0, h - patch),
        (w - patch, h - patch),
    ]
    colors: list[tuple[int, int, int]] = []
    for cx, cy in corners:
        for y in range(cy, min(cy + patch, h)):
            for x in range(cx, min(cx + patch, w)):
                colors.append(img.getpixel((x, y))[:3])
    # keep two most common rounded colors (checker white + gray)
    buckets: dict[tuple[int, int, int], int] = {}
    for r, g, b in colors:
        key = (r // 8 * 8, g // 8 * 8, b // 8 * 8)
        buckets[key] = buckets.get(key, 0) + 1
    ranked = sorted(buckets.items(), key=lambda kv: -kv[1])
    return [k for k, _ in ranked[:3]]


def _is_character_pixel(r: int, g: int, b: int) -> bool:
    """Keep skin, hair, clothes, eyes — only strip neutral backdrop."""
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    # colored pixel (red eyes, navy hair, etc.)
    if max_c - min_c > 22:
        return True
    # warm skin / face tones
    if r > g + 6 and r > b + 4 and r > 95:
        return True
    # dark ink outlines / hair
    if max_c < 95:
        return True
    return False


def _matches_background(
    r: int, g: int, b: int, bg_colors: list[tuple[int, int, int]], tol: float = 42
) -> bool:
    if _is_character_pixel(r, g, b):
        return False
    pixel = (r, g, b)
    for bg in bg_colors:
        if _color_dist(pixel, bg) <= tol:
            return True
    # pure white backdrop
    if r > 250 and g > 250 and b > 250:
        return True
    return False


def remove_background(img: Image.Image) -> Image.Image:
    """
    Edge flood-fill: only remove backdrop connected to image borders.
    Not chroma key — avoids deleting pale skin inside the silhouette.
    """
    rgb = img.convert("RGB")
    w, h = rgb.size
    bg_colors = _sample_corner_colors(rgb)
    px = rgb.load()

    removable = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    def try_add(x: int, y: int) -> None:
        r, g, b = px[x, y]
        if _matches_background(r, g, b, bg_colors):
            removable[y][x] = True
            q.append((x, y))

    for x in range(w):
        try_add(x, 0)
        try_add(x, h - 1)
    for y in range(h):
        try_add(0, y)
        try_add(w - 1, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not removable[ny][nx]:
                r, g, b = px[nx, ny]
                if _matches_background(r, g, b, bg_colors):
                    removable[ny][nx] = True
                    q.append((nx, ny))

    out = img.convert("RGBA")
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if removable[y][x]:
                r, g, b, _ = opx[x, y]
                opx[x, y] = (r, g, b, 0)
    return out
