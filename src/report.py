import json
from pathlib import Path
from typing import Dict, List


def bytes_to_mb(value: int) -> float:
    return round(value / (1024 * 1024), 2)


def build_report(images: List[Dict], duplicate_groups: List[Dict], compression_results: List[Dict]) -> Dict:
    total_original = sum(img["size_bytes"] for img in images)

    total_after = 0
    total_saved = 0
    compressed_count = 0
    skipped_count = 0
    error_count = 0

    for item in compression_results:
        status = item["status"]
        if status == "compressed":
            compressed_count += 1
            total_after += item["after_size_bytes"] or 0
            total_saved += item["saved_bytes"] or 0
        elif status == "skipped":
            skipped_count += 1
        elif status == "error":
            error_count += 1

    top_heavy = sorted(images, key=lambda x: x["size_bytes"], reverse=True)[:10]

    duplicate_summary = {
        "groups": len(duplicate_groups),
        "files_in_duplicate_groups": sum(group["count"] for group in duplicate_groups),
        "duplicate_bytes_total": sum(group["total_size_bytes"] for group in duplicate_groups),
    }

    return {
        "summary": {
            "total_images": len(images),
            "total_original_bytes": total_original,
            "total_original_mb": bytes_to_mb(total_original),
            "total_compressed_bytes": total_after,
            "total_compressed_mb": bytes_to_mb(total_after),
            "total_saved_bytes": total_saved,
            "total_saved_mb": bytes_to_mb(total_saved),
            "compressed_count": compressed_count,
            "skipped_count": skipped_count,
            "error_count": error_count,
        },
        "duplicates": duplicate_summary,
        "top_heavy_files": top_heavy,
        "duplicate_groups": duplicate_groups,
        "compression_results": compression_results,
    }


def save_report(report: Dict, report_file: Path) -> None:
    report_file.parent.mkdir(parents=True, exist_ok=True)
    with report_file.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)