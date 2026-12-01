import json

from google import genai

from app.core.config import settings
from app.schemas.ai import AIRequestAssistantResponse


async def generate_ai_response(prompt: str) -> str:
    """Generate a general AI response using Gemini."""

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
    )

    return response.text or ""


async def generate_request_suggestions(
    description: str,
) -> AIRequestAssistantResponse:
    """Generate structured request suggestions."""

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    prompt = f"""
You are an AI assistant for OpsPilot, a business workflow
and request management application.

Analyze the user's request description and generate:

1. A short, professional title.
2. An improved, clear and professional description.
3. A suitable category.
4. A priority: low, medium, or high.
5. A short explanation for the selected priority.

Rules:
- Do not invent facts that the user did not provide.
- Keep the original meaning.
- Use professional business language.
- Use high priority only when there is clear urgency or business impact.
- Otherwise prefer medium or low based on the request.
- Return valid JSON only.
- Do not include Markdown code fences.

User description:
{description}
"""

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": AIRequestAssistantResponse,
        },
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    result = json.loads(response.text)

    return AIRequestAssistantResponse.model_validate(result)