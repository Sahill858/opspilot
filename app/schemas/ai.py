from typing import Literal
from pydantic import BaseModel, Field


class AIRequestAssistantInput(BaseModel):
    description: str = Field(
        min_length=10,
        max_length=2000
    )


class AIRequestAssistantResponse(BaseModel):
    title: str = Field(max_length=200)
    description: str
    category: str = Field(max_length=100)
    priority: Literal["low", "medium", "high"]
    reason: str