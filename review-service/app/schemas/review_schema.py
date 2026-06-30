from typing import Literal

from pydantic import BaseModel, Field, model_validator

class ReviewCreate(BaseModel):
    target_type: Literal["prompt", "chat"]
    prompt_id: str | None = None
    chat_id: str | None = None
    reviewer_name: str = Field(min_length=1)
    score: int = Field(ge=1, le=5)
    feedback: str | None = None

    @model_validator(mode="after")
    def validate_target(self):
        expected = self.prompt_id if self.target_type == "prompt" else self.chat_id
        unexpected = self.chat_id if self.target_type == "prompt" else self.prompt_id
        if not expected:
            raise ValueError(f"{self.target_type}_id is required")
        if unexpected:
            raise ValueError("Only the ID matching target_type may be supplied")
        return self

class ReviewOut(ReviewCreate):
    id: str
    snapshot: str
    reviewed_at: str
