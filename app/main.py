from fastapi import FastAPI
from sqlalchemy import text
from app.api.users import router as users_router
from app.database.session import engine
from app.api.auth import router as auth_router
from app.api.requests import router as requests_router
from app.api.approvals import router as approvals_router
from app.api.workflows import router as workflows_router
from app.api import auth, requests, approvals, workflows, users, organizations
from app.api import notifications
from app.api import activity_logs
from app.api import analytics
from app.api import ai

app = FastAPI(
    title="OpsPilot API",
    description="AI-powered workflow automation platform",
    version="0.1.0",
)
app.include_router(auth_router)
app.include_router(requests_router)
app.include_router(approvals_router)
app.include_router(workflows_router)
app.include_router(users_router)
app.include_router(organizations.router)
app.include_router(notifications.router)
app.include_router(activity_logs.router)
app.include_router(analytics.router)
app.include_router(ai.router)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "opspilot-api",
    }


@app.get("/health/db")
def database_health_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }