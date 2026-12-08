"""Static metadata: trained model card, data provenance and disclaimers."""

from __future__ import annotations

from typing import Any

from app.core.config import get_settings
from app.geospatial.dataset import grid_meta, localities
from app.services import training

DATA_SOURCES = [
    {
        "label": "Indore City boundary",
        "provenance": "public_dataset",
        "note": "OpenStreetMap relation 16636427, ODbL 1.0. Not an official municipal notification boundary.",
    },
    {
        "label": "Elevation & slope",
        "provenance": "public_dataset",
        "note": "Copernicus DEM GLO-90 sampled through the free Open-Meteo Elevation API; slope derived at 250 m.",
    },
    {
        "label": "Road density & drainage proximity",
        "provenance": "public_dataset",
        "note": "OpenStreetMap major roads and mapped waterways. Municipal stormwater drain records are not available.",
    },
    {
        "label": "Historical incidents (training labels)",
        "provenance": "simulated",
        "note": "316 synthetic incident records are mapped to 250 m cells to form the labels. They are not real Indore complaints.",
    },
    {
        "label": "Rainfall observations & forecast",
        "provenance": "public_dataset",
        "note": "Open-Meteo ERA5 archive and 7-day forecast for Indore, ingested by the backend CLI.",
    },
    {
        "label": "Impervious surface (OSM landuse)",
        "provenance": "public_dataset",
        "note": "OpenStreetMap landuse polygons sampled per 250 m cell. The trained models use the bundled impervious proxy.",
    },
    {
        "label": "Locality susceptibility prior",
        "provenance": "simulated",
        "note": "Simulated locality baseline used by the demo incident generator and as one model feature.",
    },
    {
        "label": "Water-quality samples",
        "provenance": "simulated",
        "note": "None exist in the repository. The contamination head is a weak proxy screen, not a water-quality measurement.",
    },
]

DISCLAIMERS = [
    "The three prediction heads are trained, but their labels are simulated incident records.",
    "Reported metrics describe a 70/15/15 split of that simulated dataset, not real Indore outcomes.",
    "The contamination head has no water-quality labels and must be read as exposure screening.",
    "Trained coefficients are static susceptibility: live rainfall is not an input yet.",
    "Seeded complaints, incidents, population and asset records are simulated.",
]

MODEL_DISCLAIMER = (
    "Trained on simulated Indore incident labels. Metrics are not a claim of real "
    "accuracy. Use the surface to rank inspections, never as an operational warning."
)


def _legacy_metrics(card: dict[str, Any]) -> dict[str, Any]:
    water = card["targets"].get("waterlogging", {})
    test = (water.get("metrics") or {}).get("test") or {}
    return {
        "precision": test.get("precision"),
        "recall": test.get("recall"),
        "f1": test.get("f1"),
        "prAuc": test.get("prAuc"),
    }


def model_info() -> dict:
    settings = get_settings()
    card = training.load_artifact()["modelCard"]
    return {
        "name": card["name"],
        "version": settings.model_version,
        "algorithm": card["algorithm"],
        "status": "Trained on simulated incident labels; not validated on verified outcomes",
        "horizonHours": 24,
        "trainedAt": card["trainedAt"],
        "metrics": _legacy_metrics(card),
        "targets": card["targets"],
        "caveats": card["caveats"],
        "dataSources": DATA_SOURCES,
        "disclaimer": MODEL_DISCLAIMER,
    }


def meta_payload() -> dict:
    settings = get_settings()
    return {
        "app": settings.app_name,
        "phase": "5 - trained prediction models and grounded explanations",
        "city": "Indore",
        "grid": grid_meta(),
        "model": model_info(),
        "localities": localities(),
        "provenance": DATA_SOURCES,
        "disclaimers": DISCLAIMERS,
    }
