
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from google.genai.errors import ServerError

from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai import (
    AIRequestAssistantInput,
    AIRequestAssistantResponse,
)
from app.services.ai_service import (
    generate_ai_response,
    generate_request_suggestions,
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
