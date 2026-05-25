"""Generate placeholder sprite frames from reference.png (for dev before AI assets)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Install Pillow: pip install Pillow")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SPRITES = ASSETS / "sprites"
REF = ASSETS / "reference.png"
CANVAS = 256


def remove_white_background(img: Image.Image, threshold: int = 240) -> Image.Image:
    img = img.convert("RGBA")
    data = img.getdata()
    new = []
    for r, g, b, a in data:
        if r >= threshold and g >= threshold and b >= threshold:
            new.append((r, g, b, 0))
        else:
            new.append((r, g, b, a))
    img.putdata(new)
    return img


def fit_character(img: Image.Image, size: int = CANVAS) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cropped = img.crop(bbox)
    w, h = cropped.size
    scale = min(size * 0.85 / w, size * 0.85 / h)
    nw, nh = int(w * scale), int(h * scale)
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, size - nh - 8), resized)
    return canvas


def save_frame(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")


def slight_bob(img: Image.Image, dy: int) -> Image.Image:
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, dy), img)
    return out


def main() -> None:
    if not REF.exists():
        print(f"Missing {REF}")
        sys.exit(1)

    base = remove_white_background(Image.open(REF))
    base = fit_character(base)

    states = {
        "idle": 4,
        "walk_right": 4,
        "walk_left": 4,
        "drag": 1,
        "sit": 1,
        "fall": 2,
    }
    bob_offsets = [0, -2, 0, 2]

    for state, count in states.items():
        folder = SPRITES / state
        folder.mkdir(parents=True, exist_ok=True)
        for i in range(count):
            frame = base.copy()
            if state == "idle":
                frame = slight_bob(frame, bob_offsets[i % len(bob_offsets)])
            elif state.startswith("walk"):
                frame = slight_bob(frame, bob_offsets[i % len(bob_offsets)])
                if state == "walk_left":
                    frame = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            elif state == "drag":
                frame = slight_bob(frame, -12)
            elif state == "sit":
                frame = slight_bob(frame, 6)
            elif state == "fall":
                frame = slight_bob(frame, 4 + i * 8)
            save_frame(frame, folder / f"{i:02d}.png")

    manifest = {
        "display_scale": 1.0,
        "walk_pixels_per_frame": 3,
        "states": {
            "idle": {
                "frames": [f"idle/{i:02d}.png" for i in range(4)],
                "fps": 8,
                "loop": True,
            },
            "walk_right": {
                "frames": [f"walk_right/{i:02d}.png" for i in range(4)],
                "fps": 10,
                "loop": True,
            },
            "walk_left": {
                "frames": [f"walk_left/{i:02d}.png" for i in range(4)],
                "fps": 10,
                "loop": True,
            },
            "drag": {
                "frames": ["drag/00.png"],
                "fps": 1,
                "loop": True,
            },
            "sit": {
                "frames": ["sit/00.png"],
                "fps": 1,
                "loop": True,
            },
            "fall": {
                "frames": [f"fall/{i:02d}.png" for i in range(2)],
                "fps": 12,
                "loop": False,
            },
        },
    }
    (ASSETS / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote sprites under {SPRITES} and {ASSETS / 'manifest.json'}")


if __name__ == "__main__":
    main()
