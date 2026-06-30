import asyncio
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

import aiofiles
from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.config import MAX_FILE_SIZE
from app.schemas.document_schema import (
    DocumentMetadata,
    DocumentTextResponse,
    DocumentUploadResponse,
)
from app.services.extractor import InvalidDocument, extract_text, validate_document
from app.services.storage import (
    delete_document_files,
    list_metadata,
    read_extracted_text,
    read_metadata,
    save_extracted_text,
    save_metadata,
    upload_path,
)

router = APIRouter(prefix="/api/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


async def save_upload(file: UploadFile, destination: Path) -> int:
    size = 0
    async with aiofiles.open(destination, "wb") as output:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"Maximum file size is {MAX_FILE_SIZE // (1024 * 1024)} MB",
                )
            await output.write(chunk)
    if size == 0:
        raise HTTPException(status_code=422, detail="The uploaded file is empty")
    return size


@router.post("", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(file: UploadFile = File(...)):
    original_name = Path(file.filename or "").name.strip()
    extension = Path(original_name).suffix.lower()
    if not original_name or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Only PDF and DOCX files are supported")

    document_id = str(uuid4())
    stored_path = upload_path(document_id, extension)

    try:
        size = await save_upload(file, stored_path)
        await asyncio.to_thread(validate_document, stored_path, extension)
        text = await asyncio.to_thread(extract_text, stored_path, extension)
        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail="No text could be extracted; the document may require OCR",
            )

        metadata = {
            "id": document_id,
            "filename": original_name,
            "extension": extension,
            "content_type": file.content_type,
            "size": size,
            "character_count": len(text),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        await save_extracted_text(document_id, text)
        await save_metadata(document_id, metadata)
        return {**metadata, "text": text}
    except HTTPException:
        await delete_document_files(document_id, extension)
        raise
    except InvalidDocument as exc:
        await delete_document_files(document_id, extension)
        raise HTTPException(status_code=415, detail=str(exc)) from exc
    except OSError as exc:
        await delete_document_files(document_id, extension)
        raise HTTPException(status_code=500, detail="Could not store the document") from exc
    finally:
        await file.close()


@router.get("", response_model=list[DocumentMetadata])
async def list_documents():
    return await list_metadata()


@router.get("/{document_id}", response_model=DocumentMetadata)
async def get_document(document_id: UUID):
    metadata = await read_metadata(str(document_id))
    if not metadata:
        raise HTTPException(status_code=404, detail="Document not found")
    return metadata


@router.get("/{document_id}/text", response_model=DocumentTextResponse)
async def get_document_text(document_id: UUID):
    text = await read_extracted_text(str(document_id))
    if text is None:
        raise HTTPException(status_code=404, detail="Document text not found")
    return {"id": str(document_id), "text": text}


@router.delete("/{document_id}")
async def delete_document(document_id: UUID):
    metadata = await read_metadata(str(document_id))
    if not metadata:
        raise HTTPException(status_code=404, detail="Document not found")
    await delete_document_files(str(document_id), metadata["extension"])
    return {"message": "Document deleted"}

