from datetime import datetime, timezone
from sqlite3 import Connection

from app.schemas.prompt_schema import PromptCreate


def _row(row):
    return dict(row) if row else None


def get_prompts(db: Connection):
    return [
        dict(row)
        for row in db.execute("SELECT * FROM prompts WHERE id > 0 ORDER BY id DESC")
    ]


def get_prompt(db: Connection, prompt_id: int):
    return _row(db.execute("SELECT * FROM prompts WHERE id = ?", (prompt_id,)).fetchone())


def create_prompt(db: Connection, prompt: PromptCreate):
    now = datetime.now(timezone.utc).isoformat()
    values = prompt.model_dump()
    cursor = db.execute(
        """
        INSERT INTO prompts
            (name, description, content, tags, model_target, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            values["name"],
            values["description"],
            values["content"],
            values["tags"],
            values["model_target"],
            now,
            now,
        ),
    )
    db.commit()
    return get_prompt(db, cursor.lastrowid)


def delete_prompt(db: Connection, prompt_id: int):
    prompt = get_prompt(db, prompt_id)
    if prompt:
        db.execute("DELETE FROM prompts WHERE id = ?", (prompt_id,))
        db.commit()
    return prompt
