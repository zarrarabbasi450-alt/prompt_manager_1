import os
from pathlib import Path

from dotenv import load_dotenv

SERVICE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(SERVICE_DIR / ".env")

data_path = Path(os.getenv("FILE_DATA_DIR", "data")).expanduser()
if not data_path.is_absolute():
    data_path = SERVICE_DIR / data_path
DATA_DIR = data_path.resolve()
UPLOAD_DIR = DATA_DIR / "uploads"
EXTRACTED_DIR = DATA_DIR / "extracted"
METADATA_DIR = DATA_DIR / "metadata"
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE_MB", "20")) * 1024 * 1024

for directory in (UPLOAD_DIR, EXTRACTED_DIR, METADATA_DIR):
    directory.mkdir(parents=True, exist_ok=True)
