"""FastAPI application entrypoint."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, research
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.database.session import init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    await init_db()
    yield


app = FastAPI(
    title="AI Web Research Agent",
    description="Accepts a research question, searches the web, browses pages, "
    "extracts and summarizes content, and produces a cited report.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(research.router)


@app.get("/")
async def root() -> dict:
    return {
        "name": "AI Web Research Agent API",
        "docs": "/docs",
        "health": "/health",
    }
