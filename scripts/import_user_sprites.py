"""Import user-provided sprite sheets into assets/sprites/."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("pip install Pillow")
    sys.exit(1)

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pet.matting import remove_background
ASSETS = ROOT / "assets"
SPRITES = ASSETS / "sprites"
SOURCES = ASSETS / "sources"
CANVAS = 256

# Cursor workspace paths (also copied into assets/sources/)
CURSOR_ASSETS = Path(
    r"C:\Users\BX\.cursor\projects\f-homework-desk-pet\assets"
)
SOURCE_FILES = {
    "stand": "c__Users_BX_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_75f0d3ff-1515-403a-a1f6-21032d6372c0-dbc06236-59ec-497a-b90b-bb161926424c.png",
    "walk": "c__Users_BX_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_05b9ad47-7464-4849-bc4e-214bbc2c35da-7947e76a-4cfe-483a-bb0d-6aa221e78376.png",
    "drag": "c__Users_BX_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_2a39dae8-e887-4624-aedb-07e3bb2baebd-cf796b7c-af63-4d4e-be6a-3946dd34f44d.png",
    "sit": "c__Users_BX_AppData_Roaming_Cursor_User_workspaceStorage_empty-window_images_44a49ee0-7892-4e06-b817-8640b54a17ed-055172ba-17d7-4551-b1c1-7d46378fcc15.png",
}


def slice_horizontal(img: Image.Image, count: int) -> list[Image.Image]:
    w, h = img.size
    fw = w // count
    return [img.crop((i * fw, 0, (i + 1) * fw, h)) for i in range(count)]


def fit_canvas(img: Image.Image, size: int = CANVAS) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cropped = img.crop(bbox)
    w, h = cropped.size
    scale = min(size * 0.88 / w, size * 0.88 / h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = cropped.resize((nw, nh), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, size - nh - 6), resized)
    return canvas


def save_frames(frames: list[Image.Image], folder: Path) -> list[str]:
    folder.mkdir(parents=True, exist_ok=True)
    rels = []
    for i, frame in enumerate(frames):
        out = fit_canvas(remove_background(frame))
        name = f"{i:02d}.png"
        out.save(folder / name, "PNG")
        rels.append(f"{folder.name}/{name}")
    return rels


def load_source(key: str) -> Image.Image:
    local = SOURCES / f"{key}.png"
    if local.exists():
        return Image.open(local)
    remote = CURSOR_ASSETS / SOURCE_FILES[key]
    if not remote.exists():
        raise FileNotFoundError(f"Missing source: {key} ({remote})")
    SOURCES.mkdir(parents=True, exist_ok=True)
    shutil.copy2(remote, local)
    return Image.open(local)


def clear_sprite_dirs() -> None:
    for sub in ("idle", "walk_right", "walk_left", "drag", "sit", "fall"):
        d = SPRITES / sub
        if d.exists():
            for f in d.glob("*.png"):
                f.unlink()


def main() -> None:
    stand = load_source("stand")
    walk_sheet = load_source("walk")
    drag_sheet = load_source("drag")
    sit_sheet = load_source("sit")

    clear_sprite_dirs()

    stand_frame = fit_canvas(remove_background(stand))
    idle_dir = SPRITES / "idle"
    idle_dir.mkdir(parents=True, exist_ok=True)
    stand_frame.save(idle_dir / "00.png", "PNG")

    sit_frames_raw = slice_horizontal(sit_sheet, 2)
    blink = fit_canvas(remove_background(sit_frames_raw[1]))
    blink.save(idle_dir / "01.png", "PNG")
    idle_rels = ["idle/00.png", "idle/01.png"]

    walk_frames = slice_horizontal(walk_sheet, 4)
    walk_right_rels = save_frames(walk_frames, SPRITES / "walk_right")
    walk_left_frames = [f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for f in walk_frames]
    walk_left_rels = save_frames(walk_left_frames, SPRITES / "walk_left")

    drag_rels = save_frames(slice_horizontal(drag_sheet, 2), SPRITES / "drag")
    sit_rels = save_frames(slice_horizontal(sit_sheet, 2), SPRITES / "sit")

    fall_dir = SPRITES / "fall"
    fall_dir.mkdir(parents=True, exist_ok=True)
    for i, src in enumerate(slice_horizontal(drag_sheet, 2)[:2]):
        fit_canvas(remove_background(src)).save(fall_dir / f"{i:02d}.png", "PNG")
    fall_rels = ["fall/00.png", "fall/01.png"]

    manifest = {
        "pixel_art": True,
        "display_scale": 1.0,
        "walk_pixels_per_frame": 4,
        "states": {
            "idle": {"frames": idle_rels, "fps": 3, "loop": True},
            "walk_right": {"frames": walk_right_rels, "fps": 8, "loop": True},
            "walk_left": {"frames": walk_left_rels, "fps": 8, "loop": True},
            "drag": {"frames": drag_rels, "fps": 6, "loop": True},
            "sit": {"frames": sit_rels, "fps": 4, "loop": True},
            "fall": {"frames": fall_rels, "fps": 10, "loop": False},
        },
    }
    (ASSETS / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print("Imported sprites:")
    for state, cfg in manifest["states"].items():
        print(f"  {state}: {len(cfg['frames'])} frames @ {cfg['fps']} fps")


if __name__ == "__main__":
    main()
