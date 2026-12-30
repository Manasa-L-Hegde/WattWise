from typing import Any, Literal, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.core.config import settings
from app.dependencies import current_user
from app.services.module_gateway import call_module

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


@router.post("/chat")
async def energy_assistant(data: AIChatRequest, user=Depends(current_user)):
    payload = data.model_dump(exclude_none=True)
    payload["household_id"] = data.household_id or user["household_id"]
    return await call_module(settings.GENAI_SERVICE_URL, "/chat", payload, "GenAI")


@router.post("/recommendations")
async def savings_recommendations(data: AIRecommendationsRequest, user=Depends(current_user)):
    payload = data.model_dump(exclude_none=True)
    payload["household_id"] = data.household_id or user["household_id"]
    return await call_module(settings.GENAI_SERVICE_URL, "/recommendations", payload, "GenAI")


@router.post("/monthly-report")
async def monthly_report(data: AIMonthlyReportRequest, user=Depends(current_user)):
    payload = data.model_dump(exclude_none=True)
    payload["household_id"] = data.household_id or user["household_id"]
    return await call_module(settings.GENAI_SERVICE_URL, "/monthly-report", payload, "GenAI")
