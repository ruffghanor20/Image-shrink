from collections import defaultdict
from typing import Dict, List


def group_exact_duplicates(images: List[Dict]) -> List[Dict]:
    grouped = defaultdict(list)

    for image in images:
        file_hash = image.get("sha256")
        if file_hash:
            grouped[file_hash].append(image)

    duplicate_groups = []
    for file_hash, files in grouped.items():
        if len(files) > 1:
            duplicate_groups.append(
                {
                    "hash": file_hash,
                    "count": len(files),
                    "files": files,
                    "total_size_bytes": sum(f["size_bytes"] for f in files),
                }
            )

    duplicate_groups.sort(key=lambda g: g["total_size_bytes"], reverse=True)
    return duplicate_groups