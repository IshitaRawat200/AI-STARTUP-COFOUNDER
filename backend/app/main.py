from fastapi import FastAPI

from app.core.config import settings
from app.db import init_db

from app.api.routes.projects import router as projects_router
from app.api.routes.results import router as results_router
from app.api.routes.evaluation import router as evaluation_router
from app.api.routes.user import router as users_router
from app.api.routes.chatbot import router as chatbot_router
from fastapi.middleware.cors import CORSMiddleware
from app.core.logging_config import setup_logging

setup_logging()
app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description=(
        "Hierarchical AI Startup Co-Founder "
        "multi-agent system."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def root():
    return {
        "message": "AI Startup Co-Founder Team API is running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }


# Register routes
app.include_router(users_router)
app.include_router(projects_router)
app.include_router(evaluation_router)
app.include_router(results_router)
app.include_router(chatbot_router)