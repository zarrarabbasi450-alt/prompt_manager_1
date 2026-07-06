from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


def _validate_model_id(value: str | None) -> str | None:
    if value is None:
        return None
    model = value.strip()
    if not model:
        return None
    if "/" not in model:
        raise ValueError(
            "Model must be a full OpenRouter model ID "
            "(for example, openai/gpt-4o-mini) or blank"
        )
    return model

class MessageCreate(BaseModel):
    role: Literal["user"] = "user"
    content: str = Field(min_length=1)
    document_ids: list[UUID] = Field(default_factory=list)

class ChatCreate(BaseModel):
    title: str | None = None
    model: str | None = None
    document_ids: list[UUID] = Field(default_factory=list)

    @field_validator("model")
    @classmethod
    def validate_model(cls, value: str | None) -> str | None:
        return _validate_model_id(value)

class ChatStart(BaseModel):
    message: str = Field(min_length=1)
    title: str | None = None
    model: str | None = None
    document_ids: list[UUID] = Field(default_factory=list)

    @field_validator("model")
    @classmethod
    def validate_model(cls, value: str | None) -> str | None:
        return _validate_model_id(value)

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
