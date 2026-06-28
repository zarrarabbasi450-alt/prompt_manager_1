from sqlalchemy.orm import Session
from app.models.prompt_model import Prompt
from app.schemas.prompt_schema import PromptCreate

def get_prompts(db: Session):
    return db.query(Prompt).all()

def get_prompt(db: Session, prompt_id: int):
    return db.query(Prompt).filter(Prompt.id == prompt_id).first()

def create_prompt(db: Session, prompt: PromptCreate):
    db_prompt = Prompt(**prompt.dict())
    db.add(db_prompt)
    db.commit()
    db.refresh(db_prompt)
    return db_prompt

def delete_prompt(db: Session, prompt_id: int):
    prompt = get_prompt(db, prompt_id)
    if prompt:
        db.delete(prompt)
        db.commit()
    return prompt