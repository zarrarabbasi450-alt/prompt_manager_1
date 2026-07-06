from pydantic import BaseModel, Field, field_validator

class PromptBase(BaseModel):
    name: str = Field(min_length=1)
    description: str = ""
    content: str = Field(min_length=1)
    tags: str = ""
    model_target: str = ""

    @field_validator("model_target")
    @classmethod
    def validate_model_target(cls, value: str) -> str:
        model = value.strip()
        if model and "/" not in model:
            raise ValueError(
                "Model Target must be a full OpenRouter model ID "
                "(for example, openai/gpt-4o-mini) or blank"
            )
        return model

class PromptCreate(PromptBase):
    pass

class PromptOut(PromptBase):
    id: int
