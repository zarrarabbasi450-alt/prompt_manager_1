from fastapi import APIRouter, Depends, HTTPException
from sqlite3 import Connection

from app.schemas.prompt_schema import PromptCreate, PromptOut
from app.services.prompt_service import get_prompts, get_prompt, create_prompt, delete_prompt
from app.db.deps import get_db

router = APIRouter()

@router.get("/prompts", response_model=list[PromptOut])
def list_prompts(db: Connection = Depends(get_db)):
    return get_prompts(db)

@router.get("/prompts/{prompt_id}", response_model=PromptOut)
def get_single_prompt(prompt_id: int, db: Connection = Depends(get_db)):
    prompt = get_prompt(db, prompt_id)
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return prompt

@router.post("/prompts", response_model=PromptOut)
def add_prompt(prompt: PromptCreate, db: Connection = Depends(get_db)):
    return create_prompt(db, prompt)

@router.delete("/prompts/{prompt_id}")
def remove_prompt(prompt_id: int, db: Connection = Depends(get_db)):
    prompt = delete_prompt(db, prompt_id)
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return {"message": "Prompt deleted"}
