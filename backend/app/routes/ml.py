import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.core.config import settings
from app.dependencies import current_user
from app.services.module_gateway import call_module

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

router = APIRouter(prefix="/ml", tags=["Machine Learning"])


class MLRequest(BaseModel):
    task: str = Field(description="forecast, anomaly_detection, or clustering")
    household_id: str | None = None
    parameters: dict = Field(default_factory=dict)


@router.post("/predict")
async def run_ml(data: MLRequest, user=Depends(current_user)):
    household_id = data.household_id or user["household_id"]
    if settings.ML_SERVICE_URL:
        payload = data.model_dump() | {"user_id": user["id"], "household_id": household_id}
        return await call_module(settings.ML_SERVICE_URL, "/predict", payload, "ML")

    from ml.prediction_service import (
        classify_household,
        detect_anomaly,
        predict_consumption,
    )

    params = data.parameters
    if data.task == "forecast":
        result = predict_consumption(
            hour=int(params.get("hour", 18)),
            day=int(params.get("day", 15)),
            month=int(params.get("month", 6)),
            day_of_week=int(params.get("day_of_week", 1)),
            lag_1=float(params.get("lag_1", 0.8)),
            lag_24=float(params.get("lag_24", 0.75)),
        )
        return {"task": "forecast", "household_id": household_id, **result}

    if data.task == "anomaly_detection":
        result = detect_anomaly(
            consumption_kwh=float(params.get("consumption_kwh", 2.5)),
            timestamp=params.get("timestamp", "2026-06-15T18:00:00"),
            household_id=household_id,
        )
        return {"task": "anomaly_detection", "household_id": household_id, **result}

    if data.task == "clustering":
        result = classify_household(
            avg_consumption=float(params.get("avg_consumption", 0.65)),
            max_consumption=float(params.get("max_consumption", 2.1)),
            min_consumption=float(params.get("min_consumption", 0.15)),
            std_consumption=float(params.get("std_consumption", 0.32)),
            night_consumption=float(params.get("night_consumption", 0.4)),
            day_consumption=float(params.get("day_consumption", 0.85)),
        )
        return {"task": "clustering", "household_id": household_id, **result}

    raise HTTPException(
        status_code=400,
        detail="Unsupported ML task. Use 'forecast', 'anomaly_detection', or 'clustering'.",
    )
