from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

class MessageCreate(BaseModel):
    role: Literal["user"] = "user"
    content: str = Field(min_length=1)
    document_ids: list[UUID] = Field(default_factory=list)

class ChatCreate(BaseModel):
    title: str | None = None
    model: str | None = None
    document_ids: list[UUID] = Field(default_factory=list)

class ChatStart(BaseModel):
    message: str = Field(min_length=1)
    title: str | None = None
    model: str | None = None
    document_ids: list[UUID] = Field(default_factory=list)

class ChatDocumentOut(BaseModel):
    id: str
    filename: str
    extension: str
    character_count: int

class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    created_at: datetime

class ChatOut(BaseModel):
    id: str
    prompt_id: int
    title: str
    model: str = ""
    total_tokens: int
    summary: str | None = None
    created_at: datetime
    updated_at: datetime
    messages: list[MessageOut] = Field(default_factory=list)
    documents: list[ChatDocumentOut] = Field(default_factory=list)

class ChatSummaryResponse(BaseModel):
    chat_id: str
    summary: str
