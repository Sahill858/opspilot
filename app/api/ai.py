
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from google.genai.errors import ServerError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.dependencies import get_db
from app.models.user import User

from app.api.analytics import get_analytics

from app.schemas.ai import (
    AIRequestAssistantInput,
    AIRequestAssistantResponse,
    AIRequestSummarizerInput,
    AIRequestSummarizerResponse,
    AIAnalyticsInput,
    AIAnalyticsResponse,
    AIWorkflowRecommendationInput,
    AIWorkflowRecommendationResponse,
)

from app.services.ai_service import (
    generate_ai_response,
    generate_request_suggestions,
    summarize_request,
    generate_analytics_insights,
    generate_workflow_recommendations,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ai",
    tags=["AI Assistant"],
)


class AIRequest(BaseModel):
    prompt: str = Field(
        min_length=5,
        max_length=4000,
    )


class AIResponse(BaseModel):
    response: str


@router.post("/generate", response_model=AIResponse)
async def generate_response(
    data: AIRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        result = await generate_ai_response(data.prompt)
        return {"response": result}

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured",
        )

    except ServerError:
        logger.exception("Gemini service temporarily unavailable")
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again later.",
        )

    except Exception:
        logger.exception("Gemini API request failed")
        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI response",
        )


@router.post(
    "/request-assistant",
    response_model=AIRequestAssistantResponse,
)
async def request_assistant(
    data: AIRequestAssistantInput,
    current_user: User = Depends(get_current_user),
):
    try:
        result = await generate_request_suggestions(
            data.description
        )
        return result

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured",
        )

    except ServerError:
        logger.exception("Gemini service temporarily unavailable")
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again later.",
        )

    except Exception:
        logger.exception("AI request assistant failed")
        raise HTTPException(
            status_code=502,
            detail="Unable to generate request suggestions",
        )


@router.post(
    "/summarize-request",
    response_model=AIRequestSummarizerResponse,
)
async def summarize_employee_request(
    data: AIRequestSummarizerInput,
    current_user: User = Depends(get_current_user),
):
    try:
        result = await summarize_request(data.description)
        return result

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured",
        )

    except ServerError:
        logger.exception("Gemini service temporarily unavailable")
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again later.",
        )

    except Exception:
        logger.exception("AI request summarization failed")
        raise HTTPException(
            status_code=502,
            detail="Unable to summarize request",
        )


# AI Analytics Insights
@router.post(
    "/analytics-insights",
    response_model=AIAnalyticsResponse,
)
async def analytics_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Reuse existing analytics calculations and permissions.
    # Employees and approvers receive only their permitted analytics scope.
    analytics_data = get_analytics(db, current_user)

    # Convert existing analytics results into the AI input schema.
    ai_input = AIAnalyticsInput(
        total_requests=analytics_data["summary"]["total_requests"],
        pending_requests=analytics_data["summary"]["pending_requests"],
        approved_requests=analytics_data["summary"]["approved_requests"],
        rejected_requests=analytics_data["summary"]["rejected_requests"],
        total_approvals=analytics_data["approval_performance"]["total_approvals"],
        approval_rate=analytics_data["approval_performance"]["approval_rate"],
        priority_distribution=analytics_data["priority_distribution"],
        monthly_trend=analytics_data["monthly_trend"],
    )

    try:
        result = await generate_analytics_insights(ai_input)
        return result

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured",
        )

    except ServerError:
        logger.exception("Gemini service temporarily unavailable")
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again later.",
        )

    except Exception:
        logger.exception("AI analytics insights failed")
        raise HTTPException(
            status_code=502,
            detail="Unable to generate analytics insights",
        )


# AI Workflow Recommendations
@router.post(
    "/workflow-recommendations",
    response_model=AIWorkflowRecommendationResponse,
)
async def workflow_recommendations(
    data: AIWorkflowRecommendationInput,
    current_user: User = Depends(get_current_user),
):
    # Only admins and managers can create workflows.
    if current_user.role not in ("admin", "manager"):
        raise HTTPException(
            status_code=403,
            detail="Only admins and managers can generate workflow recommendations",
        )

    try:
        result = await generate_workflow_recommendations(
            data.description
        )
        return result

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="AI service is not configured",
        )

    except ServerError:
        logger.exception("Gemini service temporarily unavailable")
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again later.",
        )

    except Exception:
        logger.exception("AI workflow recommendation failed")
        raise HTTPException(
            status_code=502,
            detail="Unable to generate workflow recommendations",
        )
