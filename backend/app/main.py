"""CivicLens FastAPI application.

Phase 4 scope: complaint persistence, risk scoring parity with the frontend,
dataset metadata, and provenance-tracked ingestion of real public weather and
OpenStreetMap landuse data. The frontend still runs on its bundled data until
the integration phase; these endpoints are the contract it will switch to.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.database.seed import seed_if_empty
from app.database.session import SessionLocal, create_all
from app.routers import (
    assistant,
    city,
    complaints,
    health,
    ingestion,
    live,
    meta,
    predictions,
    risk,
    weather,
)

logger = logging.getLogger("civiclens")

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    logging.basicConfig(level=settings.log_level.upper())
    create_all()
    with SessionLocal() as db:
        created = seed_if_empty(db)
        if created:
            logger.info("Seeded %s demo complaints", created)
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    logger.info("CivicLens API ready (%s)", settings.app_env)
    yield


settings.upload_path.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="CivicLens API",
    version=settings.app_version,
    description=(
        "Trained prediction models for road damage, waterlogging and water-contact "
        "contamination exposure in Indore, plus map surfaces and grounded "
        "explanations. Labels are simulated; see /api/v1/meta and "
        "/api/v1/predictions/models for the model card."
    ),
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
app.include_router(complaints.router, prefix=settings.api_prefix)
app.include_router(risk.router, prefix=settings.api_prefix)
app.include_router(weather.router, prefix=settings.api_prefix)
app.include_router(ingestion.router, prefix=settings.api_prefix)
app.include_router(live.router, prefix=settings.api_prefix)
app.include_router(city.router, prefix=settings.api_prefix)
app.include_router(meta.router, prefix=settings.api_prefix)
app.include_router(predictions.router, prefix=settings.api_prefix)
app.include_router(assistant.router, prefix=settings.api_prefix)

app.mount("/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")
