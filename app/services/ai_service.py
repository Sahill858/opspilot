
import json

from google import genai

from app.core.config import settings
from app.schemas.ai import (
    AIRequestAssistantResponse,
    AIRequestSummarizerResponse,
    AIAnalyticsInput,
    AIAnalyticsResponse,
    AIWorkflowRecommendationResponse,
)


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


async def summarize_request(
    description: str,
) -> AIRequestSummarizerResponse:
    """Summarize a lengthy business request using Gemini."""

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    prompt = f"""
You are an AI request summarizer for OpsPilot,
a business workflow and request management application.

Analyze the following employee request and generate:

1. summary: A short overview in 1-2 sentences.
2. main_problem: The primary issue or requirement.
3. business_impact: How the issue affects work or business operations.
4. recommended_action: A practical next step for the manager.

Rules:
- Use clear and professional business language.
- Do not invent information.
- If business impact is not specified, clearly say it is not specified.
- Do not make approval decisions.
- Recommendations are suggestions only.
- Return valid JSON only.
- Do not include Markdown code fences.

Employee request:
{description}
"""

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": AIRequestSummarizerResponse,
        },
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    result = json.loads(response.text)

    return AIRequestSummarizerResponse.model_validate(result)


# AI Analytics Insights
async def generate_analytics_insights(
    analytics: AIAnalyticsInput,
) -> AIAnalyticsResponse:
    """Generate insights from aggregated organization analytics."""

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    analytics_data = analytics.model_dump()

    prompt = f"""
You are an experienced business analytics assistant
for OpsPilot, a workflow management application.

Analyze the following aggregated analytics data:

{json.dumps(analytics_data, indent=2)}

Generate:

1. overall_summary:
   A concise summary of the organization's request and approval performance.

2. key_insights:
   Important patterns and observations supported by the data.

3. potential_issues:
   Possible bottlenecks or concerns that deserve investigation.

4. recommendations:
   Practical suggestions for improving workflow efficiency.

Rules:
- Base every observation on the supplied data.
- Never invent missing information.
- Do not claim that a trend is increasing or decreasing
  unless the monthly data supports it.
- Do not assume that pending requests are overdue.
- If the dataset is empty, clearly mention insufficient data.
- Do not make approval decisions or modify records.
- Keep the language professional and easy to understand.
- Return valid JSON only.
- Do not include Markdown code fences.
"""

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": AIAnalyticsResponse,
        },
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    result = json.loads(response.text)

    return AIAnalyticsResponse.model_validate(result)


# AI Workflow Recommendations
async def generate_workflow_recommendations(
    description: str,
) -> AIWorkflowRecommendationResponse:
    """Generate AI-powered workflow structure recommendations."""

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    prompt = f"""
You are an experienced workflow architect for OpsPilot,
a business workflow and request management application.

The user wants to create a workflow for the following process:

{description}

Recommend a practical workflow with:

1. A professional workflow name.
2. A clear workflow description.
3. A brief explanation of why this workflow structure is suitable.
4. Between 1 and 5 sequential approval steps.

Each step must contain:
- step_order: Start at 1 and increase consecutively.
- name: A short, meaningful step name.
- approver_role: One of manager, approver, or admin.
- reason: Why this role should handle this step.

Rules:
- Use only these roles: manager, approver, admin.
- Never invent additional roles or specific employee identities.
- Keep the workflow as simple as possible.
- Use only steps that are reasonably necessary.
- Do not invent company policies or approval limits.
- If details are unclear, make reasonable suggestions and mention assumptions.
- Recommendations are suggestions only.
- Never create, update, or save workflows.
- Never make actual approval decisions.
- Return valid JSON only.
- Do not include Markdown code fences.
"""

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": AIWorkflowRecommendationResponse,
        },
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    result = json.loads(response.text)

    recommendation = AIWorkflowRecommendationResponse.model_validate(result)

    # Ensure step ordering is consecutive and starts at 1.
    expected_orders = list(range(1, len(recommendation.steps) + 1))
    actual_orders = [step.step_order for step in recommendation.steps]

    if actual_orders != expected_orders:
        raise RuntimeError("Gemini returned invalid workflow step ordering")

    return recommendation
