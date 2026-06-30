# llm-service/app/services/llm_service.py

import httpx
import os
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "openai/gpt-4o-mini")
SERVICE_PORT = int(os.getenv("SERVICE_PORT", "8002"))

TIMEOUT = httpx.Timeout(connect=5.0, read=120.0, write=15.0, pool=5.0)


class TokenUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

class GenerateResponse(BaseModel):
    content: str
    model: str
    usage: TokenUsage
    finish_reason: str

class LLMError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


class LLMClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client
        self.base_url = OPENROUTER_BASE_URL.rstrip("/")
        self.default_model = DEFAULT_MODEL
        self.api_key = OPENROUTER_API_KEY

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    async def _call_openrouter(self, payload: dict):
        if not self.api_key:
            raise LLMError(
                503,
                "OPENROUTER_API_KEY is not configured in llm-service/.env",
            )
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        try:
            resp = await self.client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
            )
            resp.raise_for_status()
            try:
                return resp.json()
            except ValueError as exc:
                raise LLMError(502, "OpenRouter returned invalid JSON") from exc
        except httpx.ReadTimeout as exc:
            raise LLMError(504, "OpenRouter generation timed out") from exc
        except httpx.ConnectError as exc:
            raise LLMError(503, "OpenRouter is unreachable") from exc
        except httpx.HTTPStatusError as e:
            try:
                reason = e.response.json().get("error", {}).get("message")
            except ValueError:
                reason = None
            detail = f"OpenRouter returned {e.response.status_code}"
            if reason:
                detail = f"{detail}: {reason}"
            raise LLMError(502, detail) from e
        except httpx.RequestError as e:
            raise LLMError(503, "OpenRouter request failed") from e

    async def generate(self, req) -> GenerateResponse:
        model_name = req.model or self.default_model
        messages = [
            message.model_dump() if hasattr(message, "model_dump") else message
            for message in req.messages
        ]

        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": req.temperature,
            "max_tokens": req.max_tokens,
        }

        data = await self._call_openrouter(payload)
        choices = data.get("choices") or []
        if not choices:
            raise LLMError(502, "OpenRouter returned no completion choices")
        choice = choices[0]
        usage = data.get("usage", {})
        content = choice.get("message", {}).get("content")
        if content is None:
            raise LLMError(502, "OpenRouter response did not contain message content")
        return GenerateResponse(
            content=content,
            model=data.get("model", model_name),
            usage=TokenUsage(
                prompt_tokens=usage.get("prompt_tokens", 0),
                completion_tokens=usage.get("completion_tokens", 0),
                total_tokens=usage.get("total_tokens", 0),
            ),
            finish_reason=choice.get("finish_reason", "stop"),
        )

    async def summarize(self, req) -> GenerateResponse:
        messages = [
            {
                "role": "system",
                "content": (
                    "Summarize the following conversation in one concise paragraph. "
                    "Preserve the user's goal, key decisions, and outcome."
                ),
            },
            *[
                message.model_dump() if hasattr(message, "model_dump") else message
                for message in req.messages
            ],
        ]
        request = type(
            "SummaryRequest",
            (),
            {"messages": messages, "model": None, "temperature": 0.3, "max_tokens": 256},
        )
        return await self.generate(request)
