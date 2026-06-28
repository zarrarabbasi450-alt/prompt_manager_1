from pydantic import BaseModel

class PromptBase(BaseModel):
    name: str
    description: str
    content: str
    tags: str
    model_target: str

class PromptCreate(PromptBase):
    pass

class PromptOut(PromptBase):
    id: int

    class Config:
        orm_mode = True