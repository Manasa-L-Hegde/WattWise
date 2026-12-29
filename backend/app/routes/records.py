from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Query
from app.dependencies import current_user, database
from app.schemas.records import RecordCreate, RecordUpdate

router = APIRouter(prefix="/records", tags=["Consumption Records"])

def public_record(doc):
    doc["id"] = doc.pop("_id")
    for key in ("timestamp", "created_at"):
        if isinstance(doc.get(key), datetime):
            doc[key] = doc[key].isoformat()
    return doc

@router.post("", status_code=201)
async def create_record(data: RecordCreate, user=Depends(current_user), db=Depends(database)):
    doc = data.model_dump()
    doc.update({"_id": str(uuid4()), "user_id": user["id"],
                "household_id": user["household_id"],
                "created_at": datetime.now(timezone.utc)})
    await db.records.insert_one(doc)
    return public_record(doc)

@router.get("")
async def list_records(
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    user=Depends(current_user), db=Depends(database),
):
    cursor = db.records.find({"household_id": user["household_id"]}).sort("timestamp", -1).skip(skip).limit(limit)
    return {"items": [public_record(x) async for x in cursor], "limit": limit, "skip": skip}

@router.get("/{record_id}")
async def get_record(record_id: str, user=Depends(current_user), db=Depends(database)):
    doc = await db.records.find_one({"_id": record_id, "household_id": user["household_id"]})
    if not doc:
        raise HTTPException(404, "Record not found.")
    return public_record(doc)

@router.put("/{record_id}")
async def update_record(record_id: str, data: RecordUpdate, user=Depends(current_user), db=Depends(database)):
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(400, "No fields supplied for update.")
    result = await db.records.update_one(
        {"_id": record_id, "household_id": user["household_id"]}, {"$set": changes}
    )
    if result.matched_count == 0:
        raise HTTPException(404, "Record not found.")
    doc = await db.records.find_one({"_id": record_id})
    return public_record(doc)

@router.delete("/{record_id}")
async def delete_record(record_id: str, user=Depends(current_user), db=Depends(database)):
    result = await db.records.delete_one({"_id": record_id, "household_id": user["household_id"]})
    if result.deleted_count == 0:
        raise HTTPException(404, "Record not found.")
    return {"message": "Consumption record deleted."}
