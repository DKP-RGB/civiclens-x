"""Gemini-backed explanations grounded on computed CivicLens facts.

The model receives only a compact JSON context assembled by
``app.services.training.cell_context``.  It never sees raw database rows, the
API key, or user-controlled free text.  When the key is missing or Gemini is
unreachable the caller receives a deterministic rule-based explanation instead,
so the UI always has something to render.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any

import httpx

from app.core.config import get_settings
from app.utils import cache
from app.utils.time import now_iso

logger = logging.getLogger("civiclens.gemini")

API_ROOT = "https://generativelanguage.googleapis.com/v1beta/models"
CACHE_SECONDS = 3600


class GeminiError(RuntimeError):
    """Raised when the Gemini API cannot produce a usable answer."""


SYSTEM_INSTRUCTION = (
    "You are the explanation layer of CivicLens, a prototype civic-intelligence "
    "system for Indore. Write 2-4 short sentences for a ward officer. Use only "
    "the facts in the JSON context. Do not invent locations, dates, people, "
    "measurements or certainty. State the probability, the two strongest model "
    "drivers and one practical next step. Always make clear that the score is a "
    "model output trained on simulated incidents and is not a verified forecast. "
    "For the contamination target, say explicitly that it is a weak proxy "
    "screening index without water-quality samples."
)


def _fallback(context: dict[str, Any]) -> str:
    title = context["title"].lower()
    locality = str(context["localityId"]).replace("-", " ").title()
    probability = context["probability"] * 100
    factors = context.get("factors") or []
    drivers = [factor for factor in factors if factor["direction"] == "increases"][:2]
    driver_text = ", ".join(
        f"{factor['label'].lower()} ({factor['contribution'] * 100:.0f}%)"
        for factor in drivers
    ) or "the available terrain and land-use inputs"
    step = (
        "Schedule an inspection of the nearest drain and standing-water point."
        if context["target"] in {"waterlogging", "contamination"}
        else "Schedule a pavement condition inspection and check edge drainage."
    )
    proxy = (
        " This contamination head uses a weak proxy label and no water-quality samples."
        if context["target"] == "contamination"
        else ""
    )
    return (
        f"{locality} cell {context['cellId']} has a {probability:.0f}% {title} "
        f"score, classified {context['level']}. The strongest model drivers are "
        f"{driver_text}. {step} The score is a model output trained on simulated "
        f"incident labels, not a verified forecast.{proxy}"
    )


def _request_text(context: dict[str, Any], api_key: str, model: str) -> str:
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Explain this CivicLens cell prediction to an authority "
                            "user. Context JSON:\n"
                            + json.dumps(context, ensure_ascii=False)
                        )
                    }
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 220,
            "topP": 0.8,
        },
    }
    payload: dict[str, Any] | None = None
    last_status: int | None = None
    for attempt in range(2):
        try:
            with httpx.Client(timeout=30.0, follow_redirects=True) as client:
                response = client.post(
                    f"{API_ROOT}/{model}:generateContent",
                    params={"key": api_key},
                    json=body,
                    headers={"Content-Type": "application/json"},
                )
            last_status = response.status_code
            if response.status_code in {429, 500, 502, 503, 504} and attempt == 0:
                time.sleep(1.2)
                continue
            if response.status_code >= 400:
                raise GeminiError(f"Gemini HTTP {response.status_code}")
            payload = response.json()
            break
        except httpx.HTTPError as exc:
            raise GeminiError(f"Gemini request failed: {type(exc).__name__}") from None
        except ValueError:
            raise GeminiError("Gemini returned invalid JSON") from None

    if payload is None:
        raise GeminiError(f"Gemini unavailable (HTTP {last_status or 'unknown'})")

    candidates = payload.get("candidates") or []
    if not candidates:
        raise GeminiError("Gemini returned no candidates")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(str(part.get("text") or "") for part in parts).strip()
    if not text:
        raise GeminiError("Gemini returned an empty answer")
    return text


def explain_context(context: dict[str, Any]) -> dict[str, Any]:
    """Return Gemini text when possible, otherwise a deterministic fallback."""
    settings = get_settings()
    key = settings.gemini_api_key.strip()
    model = settings.gemini_model.strip() or "gemini-3.5-flash-lite"
    cached = cache.get(_cache_key(context))
    if cached is not None:
        return {**cached, "cached": True}

    provider = "rule_based"
    text = _fallback(context)
    error: str | None = None

    if key:
        try:
            text = _request_text(context, key, model)
            provider = "gemini"
        except GeminiError as exc:
            error = str(exc)
            logger.warning("Gemini explanation fallback: %s", exc)
    else:
        error = "GEMINI_API_KEY is not configured"

    result = {
        "provider": provider,
        "model": model if provider == "gemini" else "civiclens-rule-based",
        "text": text,
        "generatedAt": now_iso(),
        "error": error,
    }
    cache.set(_cache_key(context), result, CACHE_SECONDS)
    return result


def _cache_key(context: dict[str, Any]) -> str:
    return (
        f"explain:{context['target']}:{context['cellId']}:"
        f"{round(float(context['probability']), 2)}"
    )
