from pydantic import BaseModel, Field

class PromptBase(BaseModel):
    name: str = Field(min_length=1)
    description: str = ""
    content: str = Field(min_length=1)
    tags: str = ""
    model_target: str = ""

class PromptCreate(PromptBase):
    pass

class PromptOut(PromptBase):
    id: int
