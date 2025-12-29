from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logger import logger
from app.api import leads, dashboard, gmail, events, instagram
from app.db.supabase import init_db
from app.core.scheduler import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Lead Qualification Agent...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"LLM Enabled: {settings.LLM_ENABLED}")
    logger.info(f"Gmail Enabled: {settings.GMAIL_ENABLED}")
    logger.info(f"Instagram Enabled: {settings.INSTAGRAM_ENABLED}")
    logger.info(f"Rate Limiting Enabled: {settings.RATE_LIMIT_ENABLED}")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    # Start background scheduler for automated email syncing
    if settings.GMAIL_ENABLED:
        await scheduler.start()
        logger.info("🤖 Automated email sync enabled (checks every 5 minutes)")
    
    yield
    
    # Cleanup on shutdown
    logger.info("Shutting down...")
    await scheduler.stop()


app = FastAPI(
    title="Lead Qualification Agent",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads.router, prefix=f"{settings.API_V1_PREFIX}/leads", tags=["leads"])
app.include_router(dashboard.router, prefix=f"{settings.API_V1_PREFIX}/dashboard", tags=["dashboard"])
app.include_router(gmail.router, prefix=f"{settings.API_V1_PREFIX}/gmail", tags=["gmail"])
app.include_router(instagram.router, prefix=f"{settings.API_V1_PREFIX}/instagram", tags=["instagram"])
app.include_router(events.router, prefix=f"{settings.API_V1_PREFIX}/events", tags=["events"])


@app.get("/")
async def root():
    return {
        "message": "Lead Qualification Agent API",
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "features": {
            "llm_enabled": settings.LLM_ENABLED,
            "gmail_enabled": settings.GMAIL_ENABLED,
            "rate_limiting": settings.RATE_LIMIT_ENABLED
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

