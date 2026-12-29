from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.core.config import settings
from app.dependencies import current_user
from app.services.module_gateway import call_module

router = APIRouter(prefix="/ml", tags=["Machine Learning"])

class MLRequest(BaseModel):
    task: str = Field(description="forecast, anomaly_detection, or clustering")
    household_id: str | None = None
    parameters: dict = Field(default_factory=dict)

@router.post("/predict")
async def run_ml(data: MLRequest, user=Depends(current_user)):
    payload = data.model_dump() | {"user_id": user["id"], "household_id": user["household_id"]}
    return await call_module(settings.ML_SERVICE_URL, "/predict", payload, "ML")
