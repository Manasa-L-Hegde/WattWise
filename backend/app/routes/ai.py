from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.core.config import settings
from app.dependencies import current_user
from app.services.module_gateway import call_module

router = APIRouter(prefix="/ai", tags=["Generative AI"])

class AIRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    task: str = "energy_assistant"
    context: dict = Field(default_factory=dict)

@router.post("/chat")
async def energy_assistant(data: AIRequest, user=Depends(current_user)):
    payload = data.model_dump() | {"user_id": user["id"], "household_id": user["household_id"]}
    return await call_module(settings.GENAI_SERVICE_URL, "/chat", payload, "GenAI")

@router.post("/recommendations")
async def savings_recommendations(data: AIRequest, user=Depends(current_user)):
    payload = data.model_dump() | {"user_id": user["id"], "household_id": user["household_id"]}
    return await call_module(settings.GENAI_SERVICE_URL, "/recommendations", payload, "GenAI")
