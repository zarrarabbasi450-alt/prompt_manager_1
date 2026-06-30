from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.api import llm
from app.services.llm_service import LLMClient, TIMEOUT


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        app.state.llm_client = LLMClient(client)
        yield


app = FastAPI(title="LLM Service", lifespan=lifespan)
app.include_router(llm.router)
# Backwards-compatible routes for the existing reverse-proxy configuration.
app.include_router(llm.router, prefix="/api/llm", include_in_schema=False)
