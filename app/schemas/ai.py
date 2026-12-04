
from typing import Literal
from pydantic import BaseModel, Field


# AI Request Assistant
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


# AI Request Summarizer
class AIRequestSummarizerInput(BaseModel):
    description: str = Field(
        min_length=20,
        max_length=5000
    )


class AIRequestSummarizerResponse(BaseModel):
    summary: str = Field(max_length=500)
    main_problem: str = Field(max_length=500)
    business_impact: str = Field(max_length=500)
    recommended_action: str = Field(max_length=500)


class AIAnalyticsInput(BaseModel):
    total_requests: int = Field(ge=0)
    pending_requests: int = Field(ge=0)
    approved_requests: int = Field(ge=0)
    rejected_requests: int = Field(ge=0)
    total_approvals: int = Field(ge=0)
    approval_rate: float = Field(ge=0, le=100)
    priority_distribution: list[dict]
    monthly_trend: list[dict]


class AIAnalyticsResponse(BaseModel):
    overall_summary: str
    key_insights: list[str]
    potential_issues: list[str]
    recommendations: list[str]
