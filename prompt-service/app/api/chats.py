from fastapi import APIRouter, Depends, HTTPException, Request
from sqlite3 import Connection
from uuid import UUID

from app.db.deps import get_db
from app.schemas.chat_schema import (
    ChatCreate,
    ChatStart,
    ChatSummaryResponse,
    MessageCreate,
    ChatOut,
)
from app.services.chat_service import (
    add_message_to_chat,
    create_chat,
    create_document_chat,
    delete_chat,
    get_chat_by_id,
    get_chats,
    summarize_chat,
    ResourceNotFound,
)
from app.services.llm_client import LLMServiceError
from app.services.file_client import FileServiceError

router = APIRouter()


@router.post("/chats", response_model=ChatOut)
async def start_document_chat(
    chat_data: ChatStart,
    request: Request,
    db: Connection = Depends(get_db),
):
    try:
        return await create_document_chat(
            db,
            chat_data,
            request.app.state.llm_client,
            request.app.state.file_client,
        )
    except LLMServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    except FileServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post("/prompts/{prompt_id}/execute", response_model=ChatOut)
async def execute_prompt(
    prompt_id: int,
    request: Request,
    chat_data: ChatCreate | None = None,
    db: Connection = Depends(get_db),
):
    try:
        return await create_chat(
            db,
            prompt_id,
            chat_data or ChatCreate(),
            request.app.state.llm_client,
            request.app.state.file_client,
        )
    except ResourceNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    except FileServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post("/chats/{chat_id}/messages", response_model=ChatOut)
async def continue_chat(
    chat_id: UUID,
    message: MessageCreate,
    request: Request,
    db: Connection = Depends(get_db),
):
    try:
        return await add_message_to_chat(
            db,
            str(chat_id),
            message,
            request.app.state.llm_client,
            request.app.state.file_client,
        )
    except ResourceNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    except FileServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("/chats", response_model=list[ChatOut])
def list_chats(prompt_id: int | None = None, db: Connection = Depends(get_db)):
    return get_chats(db, prompt_id)


@router.get("/chats/{chat_id}", response_model=ChatOut)
def get_chat(chat_id: UUID, db: Connection = Depends(get_db)):
    chat = get_chat_by_id(db, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.delete("/chats/{chat_id}")
def remove_chat(chat_id: UUID, db: Connection = Depends(get_db)):
    chat = delete_chat(db, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {"message": "Chat deleted"}


@router.post("/chats/{chat_id}/summary", response_model=ChatSummaryResponse)
async def summarize(
    chat_id: UUID,
    request: Request,
    db: Connection = Depends(get_db),
):
    try:
        return await summarize_chat(db, str(chat_id), request.app.state.llm_client)
    except ResourceNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
