from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, field_validator

from app.services.llm_service import LLMError

router = APIRouter()


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)

class GenerateRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)
    model: str | None = None
    temperature: float = Field(default=0.7, ge=0, le=2)
    max_tokens: int = Field(default=2048, ge=1, le=8192)

    @field_validator("model")
    @classmethod
    def validate_model(cls, value: str | None) -> str | None:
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

class TokenUsage(BaseModel):
    prompt_tokens: int = Field(ge=0)
    completion_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)

class GenerateResponse(BaseModel):
    content: str
    model: str
    usage: TokenUsage
    finish_reason: str

class SummarizeRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)

@router.get("/health")
async def health(request: Request):
    configured = request.app.state.llm_client.is_configured
    return {"status": "ready" if configured else "not_configured", "configured": configured}

@router.get("/models")
async def models(request: Request):
    return {"models": [request.app.state.llm_client.default_model]}

@router.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest, request: Request):
    try:
        return await request.app.state.llm_client.generate(req)
    except LLMError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e

@router.post("/summarize", response_model=GenerateResponse)
async def summarize(req: SummarizeRequest, request: Request):
    try:
        return await request.app.state.llm_client.summarize(req)
    except LLMError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e
