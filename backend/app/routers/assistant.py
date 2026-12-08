"""Grounded explanation endpoint backed by Gemini."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.common import CamelModel
from app.schemas.enums import PredictionTarget
from app.services import gemini, training

router = APIRouter(prefix="/assistant", tags=["assistant"])


class ExplainRequest(CamelModel):
    cell_id: str
    target: PredictionTarget = "waterlogging"


@router.post("/explain")
def explain(payload: ExplainRequest) -> dict:
    artifact = training.load_artifact()
    context = training.cell_context(artifact, payload.target, payload.cell_id)
    if context is None:
        raise HTTPException(status_code=404, detail="Grid cell not found")
    explanation = gemini.explain_context(context)
    return {
        "cellId": context["cellId"],
        "target": context["target"],
        "title": context["title"],
        "probability": context["probability"],
        "level": context["level"],
        "factors": context["factors"],
        "provider": explanation["provider"],
        "model": explanation["model"],
        "text": explanation["text"],
        "generatedAt": explanation["generatedAt"],
        "error": explanation["error"],
        "cached": explanation.get("cached", False),
        "caveat": context["caveat"],
    }
