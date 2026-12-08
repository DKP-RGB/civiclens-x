"""Trained prediction surfaces for the three CivicLens goals."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.schemas.enums import PredictionTarget
from app.services import training

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/surface")
def prediction_surface(
    target: PredictionTarget = Query(default="waterlogging"),
) -> dict:
    artifact = training.load_artifact()
    return training.predict_surface(artifact, target)


@router.get("/models")
def prediction_models() -> dict:
    artifact = training.load_artifact()
    return {
        "modelCard": artifact["modelCard"],
        "coefficients": {
            target: {
                "intercept": model["intercept"],
                "weights": model["coefficients"],
                "positives": model["positives"],
                "prevalence": model["prevalence"],
                "labelDefinition": model["labelDefinition"],
                "metrics": model["metrics"],
            }
            for target, model in artifact["models"].items()
        },
        "trainedAt": artifact["trainedAt"],
    }


@router.get("/cells/{cell_id}")
def prediction_cell(
    cell_id: str,
    target: PredictionTarget = Query(default="waterlogging"),
) -> dict:
    artifact = training.load_artifact()
    context = training.cell_context(artifact, target, cell_id)
    if context is None:
        raise HTTPException(status_code=404, detail="Grid cell not found")
    return context
