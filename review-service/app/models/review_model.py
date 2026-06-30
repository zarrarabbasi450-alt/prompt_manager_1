from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class Review(BaseModel):
    id: str
    target_type: Literal["prompt", "chat"]
    prompt_id: str | None = None
    chat_id: str | None = None
    snapshot: str
    reviewer_name: str
    score: int
    feedback: str | None = None
    reviewed_at: datetime
