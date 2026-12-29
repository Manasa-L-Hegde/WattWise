import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.database import get_db
from app.core.security import decode_access_token

bearer = HTTPBearer(auto_error=False)

def database():
    try:
        return get_db()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

async def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db=Depends(database),
):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Login required. Send a Bearer token.")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    user = await db.users.find_one({"_id": user_id}, {"password_hash": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User account not found.")
    user["id"] = user.pop("_id")
    return user

def admin_user(user=Depends(current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required.")
    return user
