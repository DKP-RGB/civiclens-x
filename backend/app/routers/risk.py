"""Risk surface API: current scores, single cells and what-if scenarios."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.geospatial.dataset import cell_map
from app.models.cell_feature import CellFeature
from app.schemas.enums import DrainageCondition, RiskCategory
from app.schemas.risk import (
    CellRiskOut,
    LocalityRiskOut,
    RiskInputsOut,
    RiskResponse,
    RiskSummaryResponse,
    ScenarioOut,
    ScenarioRequest,
    ScenarioResponse,
)
from app.services import risk as service
from app.services import susceptibility
from app.services.live_weather import LiveWeatherError, fetch_live_weather

router = APIRouter(prefix="/risk", tags=["risk"])


def _inputs(
    rain1h: float,
    rain3h: float,
    rain24h: float,
    drainage: DrainageCondition | None,
    impervious: float | None,
) -> service.RiskInputs:
    return service.RiskInputs(
        rain1h=rain1h,
        rain3h=rain3h,
        rain24h=rain24h,
        drainage_multiplier=service.DRAINAGE_MULTIPLIER[drainage] if drainage else None,
        impervious_override=impervious,
    )


@router.get("", response_model=RiskResponse)
def get_risk(
    category: RiskCategory = "waterlogging",
    rain1h: float = Query(default=12, ge=0, le=500),
    rain3h: float = Query(default=30, ge=0, le=800),
    rain24h: float = Query(default=105, ge=0, le=2000),
    drainage: DrainageCondition | None = None,
    impervious: float | None = Query(default=None, ge=0, le=1),
) -> RiskResponse:
    inputs = _inputs(rain1h, rain3h, rain24h, drainage, impervious)
    risks = service.compute_city_risks(category, inputs)
    return RiskResponse(
        category=category,
        inputs=RiskInputsOut(rain1h=rain1h, rain3h=rain3h, rain24h=rain24h),
        summary=service.summarize_risks(risks),
        cells=risks,
    )


@router.get("/summary", response_model=RiskSummaryResponse)
def get_summary(
    category: RiskCategory = "waterlogging",
    rain1h: float = Query(default=12, ge=0, le=500),
    rain3h: float = Query(default=30, ge=0, le=800),
    rain24h: float = Query(default=105, ge=0, le=2000),
) -> RiskSummaryResponse:
    inputs = _inputs(rain1h, rain3h, rain24h, None, None)
    risks = service.compute_city_risks(category, inputs)
    return RiskSummaryResponse(
        category=category,
        inputs=RiskInputsOut(rain1h=rain1h, rain3h=rain3h, rain24h=rain24h),
        summary=service.summarize_risks(risks),
        top_cells=service.get_top_risk_cells(risks, 10),
    )


@router.get("/surface")
def get_surface(
    rain1h: float | None = Query(default=None, ge=0, le=500),
    rain3h: float | None = Query(default=None, ge=0, le=800),
    rain24h: float | None = Query(default=None, ge=0, le=2000),
    db: Session = Depends(get_db),
) -> dict:
    """Compact map surface from the terrain-wetness screening index.

    When rainfall is omitted the live Open-Meteo nowcast is used; if that is
    unreachable the demo scenario is used and the source says so.
    """
    source = "request"
    if rain1h is None or rain3h is None or rain24h is None:
        try:
            live = fetch_live_weather()
            nowcast = live["nowcastMm"]
            rain1h, rain3h, rain24h = nowcast["next1h"], nowcast["next3h"], nowcast["next24h"]
            source = "open-meteo-live"
        except LiveWeatherError:
            demo = service.DEMO_RISK_INPUTS
            rain1h, rain3h, rain24h = demo.rain1h, demo.rain3h, demo.rain24h
            source = "demo-fallback"

    built_up = {
        row.cell_id: row.built_up_share
        for row in db.execute(select(CellFeature)).scalars()
        # The ingestion writes a row for every cell, including cells with no
        # mapped land-use. A row with all three shares at zero means "not
        # mapped", so those cells must keep the bundled proxy instead of being
        # treated as measured zero built-up.
        if row.built_up_share > 0 or row.green_share > 0 or row.water_share > 0
    }
    return susceptibility.compute_surface(
        susceptibility.RainfallInputs(rain1h, rain3h, rain24h, source),
        built_up,
    )


@router.get("/cells/{cell_id}", response_model=CellRiskOut)
def get_cell_risk(
    cell_id: str,
    category: RiskCategory = "waterlogging",
) -> CellRiskOut:
    cell = cell_map().get(cell_id)
    if cell is None:
        raise HTTPException(status_code=404, detail="Grid cell not found")
    return CellRiskOut.model_validate(
        service.compute_cell_risk(cell, category, service.DEMO_RISK_INPUTS)
    )


@router.post("/simulate", response_model=ScenarioResponse)
def simulate(payload: ScenarioRequest) -> ScenarioResponse:
    baseline = service.compute_city_risks(payload.category, service.DEMO_RISK_INPUTS)
    scenario = service.simulate_scenario(
        payload.category,
        baseline,
        payload.rainfall_mm_per_hour,
        payload.rainfall_duration_hours,
        payload.drainage_condition,
        payload.impervious_pct,
    )
    localities: list[LocalityRiskOut] = [
        LocalityRiskOut.model_validate(item)
        for item in service.get_locality_risk_summaries(scenario)
    ]
    return ScenarioResponse(
        scenario=ScenarioOut(
            category=payload.category,
            rainfall_mm_per_hour=payload.rainfall_mm_per_hour,
            rainfall_duration_hours=payload.rainfall_duration_hours,
            drainage_condition=payload.drainage_condition,
            impervious_pct=payload.impervious_pct,
            total_rainfall_mm=payload.rainfall_mm_per_hour * payload.rainfall_duration_hours,
        ),
        baseline_summary=service.summarize_risks(baseline),
        scenario_summary=service.summarize_risks(scenario),
        localities=localities,
        cells=scenario,
    )
