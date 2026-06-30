import asyncio
import json
from pathlib import Path

from app.config import EXTRACTED_DIR, METADATA_DIR, UPLOAD_DIR


def upload_path(document_id: str, extension: str) -> Path:
    return UPLOAD_DIR / f"{document_id}{extension}"


def extracted_path(document_id: str) -> Path:
    return EXTRACTED_DIR / f"{document_id}.txt"


def metadata_path(document_id: str) -> Path:
    return METADATA_DIR / f"{document_id}.json"


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


async def save_extracted_text(document_id: str, text: str) -> None:
    await asyncio.to_thread(_write_text, extracted_path(document_id), text)


async def save_metadata(document_id: str, metadata: dict) -> None:
    serialized = json.dumps(metadata, ensure_ascii=False, indent=2)
    await asyncio.to_thread(_write_text, metadata_path(document_id), serialized)


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


async def read_metadata(document_id: str) -> dict | None:
    path = metadata_path(document_id)
    if not path.is_file():
        return None
    try:
        return await asyncio.to_thread(_read_json, path)
    except (OSError, json.JSONDecodeError):
        return None


async def read_extracted_text(document_id: str) -> str | None:
    path = extracted_path(document_id)
    if not path.is_file():
        return None
    return await asyncio.to_thread(path.read_text, encoding="utf-8")


def _list_metadata() -> list[dict]:
    documents = []
    for path in METADATA_DIR.glob("*.json"):
        try:
            documents.append(_read_json(path))
        except (OSError, json.JSONDecodeError):
            continue
    return sorted(documents, key=lambda item: item.get("created_at", ""), reverse=True)


async def list_metadata() -> list[dict]:
    return await asyncio.to_thread(_list_metadata)


def _delete_paths(paths: list[Path]) -> None:
    for path in paths:
        path.unlink(missing_ok=True)


async def delete_document_files(document_id: str, extension: str) -> None:
    await asyncio.to_thread(
        _delete_paths,
        [
            upload_path(document_id, extension),
            extracted_path(document_id),
            metadata_path(document_id),
        ],
    )
