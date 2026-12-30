import sys
from pathlib import Path
from typing import Any, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.core.config import settings
from app.dependencies import current_user
from app.services.module_gateway import call_module

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

router = APIRouter(prefix="/ai", tags=["Generative AI"])

DatasetSourceType = Literal["auto", "uci_hourly", "uci_daily", "synthetic_indian"]


class AIChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1500)
    household_id: Optional[str] = None
    history: list[dict[str, str]] = Field(default_factory=list)
    dataset_source: DatasetSourceType = "auto"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    tariff_per_kwh: Optional[float] = Field(default=None, gt=0.0)
    currency: str = "INR"
    ml_context: Optional[dict[str, Any]] = None


class AIRecommendationsRequest(BaseModel):
    household_id: Optional[str] = None
    dataset_source: DatasetSourceType = "auto"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    tariff_per_kwh: Optional[float] = Field(default=None, gt=0.0)
    currency: str = "INR"
    household_profile: Optional[dict[str, Any]] = None
    ml_context: Optional[dict[str, Any]] = None
    max_recommendations: int = Field(default=5, ge=1, le=8)


class AIMonthlyReportRequest(BaseModel):
    household_id: Optional[str] = None
    year: int = Field(..., ge=2000, le=2100)
    month: int = Field(..., ge=1, le=12)
    dataset_source: DatasetSourceType = "auto"
    tariff_per_kwh: Optional[float] = Field(default=None, gt=0.0)
    currency: str = "INR"
    ml_context: Optional[dict[str, Any]] = None
    include_markdown: bool = False


def _ensure_local_datasets(data_dir: Path) -> None:
    """Create sample datasets on ephemeral hosts (e.g. Render) if missing."""
    synth_path = data_dir / "raw" / "synthetic_indian_households.csv"
    if synth_path.exists():
        return
    import numpy as np
    import pandas as pd

    (data_dir / "raw").mkdir(parents=True, exist_ok=True)
    (data_dir / "processed").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    ts = pd.date_range("2026-05-01", "2026-06-30 23:00:00", freq="h")
    rows = []
    for hid in ("IN_HOME_001", "IN_HOME_002", "IN_HOME_003"):
        base_load = 0.45 + 0.35 * ((ts.hour >= 18) & (ts.hour <= 22)) + 0.15 * ((ts.hour >= 7) & (ts.hour <= 10))
        vals = np.round(np.clip(base_load + rng.normal(0, 0.08, len(ts)), 0.05, None), 4)
        anom = np.zeros(len(ts), dtype=int)
        anom[[100, 500, 900]] = 1
        vals[[100, 500, 900]] = np.round(vals[[100, 500, 900]] * 3.5, 4)
        rows.append(
            pd.DataFrame({
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "household_id": hid,
                "consumption_kwh": vals,
                "anomaly_label": anom,
            })
        )
    pd.concat(rows, ignore_index=True).to_csv(synth_path, index=False)


@router.post("/chat")
async def energy_assistant(data: AIChatRequest, user=Depends(current_user)):
    payload = data.model_dump(exclude_none=True)
    payload["household_id"] = data.household_id or user["household_id"]
    if settings.GENAI_SERVICE_URL:
        return await call_module(settings.GENAI_SERVICE_URL, "/chat", payload, "GenAI")

    from genai.chatbot import answer_energy_question
    from genai.config import get_settings
    from genai.data_summary import DatasetNotFoundError, HouseholdNotFoundError
    from genai.schemas import ChatRequest

    ai_settings = get_settings()
    _ensure_local_datasets(ai_settings.data_dir)
    try:
        return answer_energy_question(ChatRequest(**payload), settings=ai_settings)
    except HouseholdNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/recommendations")
async def savings_recommendations(data: AIRecommendationsRequest, user=Depends(current_user)):
    payload = data.model_dump(exclude_none=True)
    payload["household_id"] = data.household_id or user["household_id"]
    if settings.GENAI_SERVICE_URL:
        return await call_module(settings.GENAI_SERVICE_URL, "/recommendations", payload, "GenAI")

    from genai.config import get_settings
    from genai.data_summary import DatasetNotFoundError, HouseholdNotFoundError
    from genai.recommendations import generate_recommendations
    from genai.schemas import RecommendationRequest

    ai_settings = get_settings()
    _ensure_local_datasets(ai_settings.data_dir)
    try:
        return generate_recommendations(RecommendationRequest(**payload), settings=ai_settings)
    except HouseholdNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/monthly-report")
async def monthly_report(data: AIMonthlyReportRequest, user=Depends(current_user)):
    payload = data.model_dump(exclude_none=True)
    payload["household_id"] = data.household_id or user["household_id"]
    if settings.GENAI_SERVICE_URL:
        return await call_module(settings.GENAI_SERVICE_URL, "/monthly-report", payload, "GenAI")

    from genai.config import get_settings
    from genai.data_summary import DatasetNotFoundError, HouseholdNotFoundError
    from genai.report_generator import generate_monthly_report
    from genai.schemas import MonthlyReportRequest

    ai_settings = get_settings()
    _ensure_local_datasets(ai_settings.data_dir)
    try:
        return generate_monthly_report(MonthlyReportRequest(**payload), settings=ai_settings)
    except HouseholdNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatasetNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
