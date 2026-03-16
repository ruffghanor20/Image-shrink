import hashlib
from pathlib import Path
from typing import Dict, List, Optional

from PIL import Image

from config import SUPPORTED_EXTENSIONS


def sha256_file(file_path: Path, chunk_size: int = 65536) -> str:
    hasher = hashlib.sha256()
    with file_path.open("rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


def safe_image_size(file_path: Path) -> tuple[Optional[int], Optional[int], Optional[str]]:
    try:
        with Image.open(file_path) as img:
            width, height = img.size
            fmt = img.format
            return width, height, fmt
    except Exception:
        return None, None, None


def scan_images(input_dir: Path) -> List[Dict]:
    results: List[Dict] = []

    if not input_dir.exists():
        return results

    for file_path in input_dir.rglob("*"):
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        size_bytes = file_path.stat().st_size
        width, height, img_format = safe_image_size(file_path)

        file_hash = None
        try:
            file_hash = sha256_file(file_path)
        except Exception:
            pass

        results.append(
            {
                "name": file_path.name,
                "path": str(file_path.resolve()),
                "folder": str(file_path.parent.resolve()),
                "extension": file_path.suffix.lower(),
                "size_bytes": size_bytes,
                "width": width,
                "height": height,
                "format": img_format,
                "sha256": file_hash,
            }
        )

    return results