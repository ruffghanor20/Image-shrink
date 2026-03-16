from pathlib import Path
from typing import Dict, Optional

from PIL import Image

from config import (
    CONVERT_PNG_TO_JPEG,
    JPEG_QUALITY,
    KEEP_ORIGINAL_FOLDER_STRUCTURE,
    MAX_WIDTH,
    MIN_FILE_SIZE_BYTES,
    MIN_WIDTH_TO_RESIZE,
    OUTPUT_DIR,
    WEBP_QUALITY,
)


def ensure_output_path(input_path: Path, input_root: Path) -> Path:
    if KEEP_ORIGINAL_FOLDER_STRUCTURE:
        relative = input_path.relative_to(input_root)
        output_dir = OUTPUT_DIR / relative.parent
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir / relative.name

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR / input_path.name


def should_skip(image_info: Dict) -> tuple[bool, str]:
    size_bytes = image_info.get("size_bytes") or 0
    width = image_info.get("width") or 0

    if size_bytes < MIN_FILE_SIZE_BYTES:
        return True, "arquivo muito pequeno para ganho relevante"

    if width and width < MIN_WIDTH_TO_RESIZE:
        return True, "imagem pequena, compressão tende a ter pouco ganho"

    return False, ""


def resize_if_needed(img: Image.Image, max_width: int) -> Image.Image:
    width, height = img.size
    if width <= max_width:
        return img

    new_height = int((max_width / width) * height)
    return img.resize((max_width, new_height), Image.LANCZOS)


def has_alpha(img: Image.Image) -> bool:
    if img.mode in ("RGBA", "LA"):
        return True
    if img.mode == "P":
        return "transparency" in img.info
    return False


def compress_one(image_info: Dict, input_root: Path) -> Dict:
    input_path = Path(image_info["path"])
    output_path = ensure_output_path(input_path, input_root)

    skip, reason = should_skip(image_info)
    if skip:
        return {
            "source": str(input_path),
            "output": None,
            "status": "skipped",
            "reason": reason,
            "before_size_bytes": image_info["size_bytes"],
            "after_size_bytes": None,
            "saved_bytes": 0,
        }

    try:
        with Image.open(input_path) as img:
            original_mode = img.mode
            img = resize_if_needed(img, MAX_WIDTH)
            ext = input_path.suffix.lower()

            final_output_path: Optional[Path] = output_path

            if ext in {".jpg", ".jpeg"}:
                rgb = img.convert("RGB")
                final_output_path = output_path.with_suffix(".jpg")
                rgb.save(
                    final_output_path,
                    format="JPEG",
                    quality=JPEG_QUALITY,
                    optimize=True,
                )

            elif ext == ".png":
                if has_alpha(img) and not CONVERT_PNG_TO_JPEG:
                    final_output_path = output_path.with_suffix(".png")
                    img.save(final_output_path, format="PNG", optimize=True)
                else:
                    rgb = img.convert("RGB")
                    final_output_path = output_path.with_suffix(".jpg")
                    rgb.save(
                        final_output_path,
                        format="JPEG",
                        quality=JPEG_QUALITY,
                        optimize=True,
                    )

            elif ext == ".webp":
                rgb = img.convert("RGB")
                final_output_path = output_path.with_suffix(".webp")
                rgb.save(
                    final_output_path,
                    format="WEBP",
                    quality=WEBP_QUALITY,
                    optimize=True,
                )

            else:
                return {
                    "source": str(input_path),
                    "output": None,
                    "status": "skipped",
                    "reason": "formato não suportado para compressão",
                    "before_size_bytes": image_info["size_bytes"],
                    "after_size_bytes": None,
                    "saved_bytes": 0,
                }

        after_size = final_output_path.stat().st_size if final_output_path and final_output_path.exists() else 0
        before_size = image_info["size_bytes"]
        saved = max(before_size - after_size, 0)

        return {
            "source": str(input_path),
            "output": str(final_output_path) if final_output_path else None,
            "status": "compressed",
            "reason": "",
            "before_size_bytes": before_size,
            "after_size_bytes": after_size,
            "saved_bytes": saved,
            "original_mode": original_mode,
        }

    except Exception as exc:
        return {
            "source": str(input_path),
            "output": None,
            "status": "error",
            "reason": str(exc),
            "before_size_bytes": image_info["size_bytes"],
            "after_size_bytes": None,
            "saved_bytes": 0,
        }