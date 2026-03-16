from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
REPORTS_DIR = BASE_DIR / "reports"

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

JPEG_QUALITY = 75
WEBP_QUALITY = 75
MAX_WIDTH = 1920

MIN_FILE_SIZE_BYTES = 200 * 1024  # 200 KB
MIN_WIDTH_TO_RESIZE = 800

CONVERT_PNG_TO_JPEG = False
KEEP_ORIGINAL_FOLDER_STRUCTURE = False

REPORT_FILE = REPORTS_DIR / "optimization_report.json"