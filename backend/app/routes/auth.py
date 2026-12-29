from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError
from app.dependencies import database
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", status_code=201)
async def register(data: RegisterRequest, db=Depends(database)):
    user_id, household_id = str(uuid4()), str(uuid4())
    user = {
        "_id": user_id, "name": data.name.strip(), "email": data.email.lower(),
        "password_hash": hash_password(data.password), "role": "household_user",
        "household_id": household_id, "created_at": datetime.now(timezone.utc),
    }
    household = {
        "_id": household_id, "name": data.household_name.strip(),
        "owner_user_id": user_id, "created_at": datetime.now(timezone.utc),
    }
    try:
        await db.users.insert_one(user)
        await db.households.insert_one(household)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="This email is already registered.")
    token = create_access_token(user_id, user["role"], household_id)
    return {
        "access_token": token, "token_type": "bearer",
        "user": {"id": user_id, "name": user["name"], "email": user["email"],
                 "role": user["role"], "household_id": household_id},
    }

@router.post("/login")
async def login(data: LoginRequest, db=Depends(database)):
    user = await db.users.find_one({"email": data.email.lower()})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    token = create_access_token(user["_id"], user["role"], user["household_id"])
    return {
        "access_token": token, "token_type": "bearer",
        "user": {"id": user["_id"], "name": user["name"], "email": user["email"],
                 "role": user["role"], "household_id": user["household_id"]},
    }
