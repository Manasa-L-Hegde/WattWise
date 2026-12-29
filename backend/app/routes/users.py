from fastapi import APIRouter, Depends
from app.dependencies import current_user, database

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me")
async def my_profile(user=Depends(current_user)):
    return user

@router.patch("/me")
async def update_profile(payload: dict, user=Depends(current_user), db=Depends(database)):
    allowed = {"name"}
    changes = {k: v for k, v in payload.items() if k in allowed and isinstance(v, str) and v.strip()}
    if not changes:
        return {"message": "No supported profile fields supplied."}
    await db.users.update_one({"_id": user["id"]}, {"$set": changes})
    return await db.users.find_one({"_id": user["id"]}, {"password_hash": 0, "_id": 0})
