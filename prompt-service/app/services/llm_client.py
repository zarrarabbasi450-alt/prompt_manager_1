import os

import httpx
from dotenv import load_dotenv

load_dotenv()

LLM_SERVICE_URL = os.getenv("LLM_SERVICE_URL", "http://127.0.0.1:8002")
LLM_SERVICE_BASE_PATH = os.getenv("LLM_SERVICE_BASE_PATH", "/api/llm")

TIMEOUT = httpx.Timeout(connect=2.0, read=60.0, write=10.0, pool=5.0)


class LLMServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


class LLMClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def _request(self, path: str, payload: dict):
        url = f"{LLM_SERVICE_URL.rstrip('/')}{path}"
        try:
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            try:
                return response.json()
            except ValueError as exc:
                raise LLMServiceError(502, "LLM service returned invalid JSON") from exc
        except httpx.ReadTimeout as exc:
            raise LLMServiceError(504, "LLM service timed out") from exc
        except httpx.ConnectError as exc:
            raise LLMServiceError(503, "LLM service unreachable") from exc
        except httpx.HTTPStatusError as exc:
            try:
                reason = exc.response.json().get("detail")
            except ValueError:
                reason = None
            detail = f"LLM service returned {exc.response.status_code}"
            if reason:
                detail = f"{detail}: {reason}"
            if exc.response.status_code == 503:
                status_code = 503
            elif exc.response.status_code == 504:
                status_code = 504
            else:
                status_code = 502
            raise LLMServiceError(status_code, detail) from exc
        except httpx.RequestError as exc:
            raise LLMServiceError(503, "LLM service request failed") from exc

    async def generate(self, messages, model=None):
        payload = {"messages": messages}
        if model:
            payload["model"] = model
        data = await self._request(f"{LLM_SERVICE_BASE_PATH}/generate", payload)
        return {
            "content": data["content"],
            "usage": data["usage"],
            "model": data.get("model", model or ""),
            "finish_reason": data.get("finish_reason", "stop"),
        }

    async def summarize(self, messages, model=None):
        payload = {"messages": messages}
        data = await self._request(f"{LLM_SERVICE_BASE_PATH}/summarize", payload)
        return {
            "content": data["content"],
            "usage": data.get("usage", {}),
            "model": data.get("model", model or ""),
            "finish_reason": data.get("finish_reason", "stop"),
        }
