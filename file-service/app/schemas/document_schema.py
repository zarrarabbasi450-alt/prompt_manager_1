from datetime import datetime

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    id: str
    filename: str
    extension: str
    content_type: str | None = None
    size: int = Field(ge=1)
    character_count: int = Field(ge=1)
    created_at: datetime


class DocumentUploadResponse(DocumentMetadata):
    text: str


class DocumentTextResponse(BaseModel):
    id: str
    text: str
