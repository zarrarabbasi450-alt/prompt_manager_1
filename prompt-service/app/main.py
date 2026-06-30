from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import prompts, chats
from app.db.database import init_database
from app.services.file_client import FileServiceClient
from app.services.llm_client import LLMClient, TIMEOUT


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        app.state.llm_client = LLMClient(client)
        app.state.file_client = FileServiceClient(client)
        yield


app = FastAPI(title="Prompt Service", lifespan=lifespan)

# CORS for frontend during development
app.add_middleware(
	CORSMiddleware,
	allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(prompts.router, prefix="/api")
app.include_router(chats.router, prefix="/api")
