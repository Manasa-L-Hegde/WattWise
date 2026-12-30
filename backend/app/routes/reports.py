from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query
from app.dependencies import current_user, database

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/summary")
async def consumption_summary(
    user=Depends(current_user), db=Depends(database),
):
    pipeline = [
        {"$match": {"household_id": user["household_id"]}},
        {"$group": {"_id": None, "total_kwh": {"$sum": "$consumption_kwh"},
                    "average_kwh": {"$avg": "$consumption_kwh"}, "count": {"$sum": 1}}},
    ]
    cursor = await db.records.aggregate(pipeline)
    rows = [x async for x in cursor]
    if not rows:
        return {"total_kwh": 0, "average_kwh": 0, "record_count": 0}
    item = rows[0]
    return {"total_kwh": round(item["total_kwh"], 3),
            "average_kwh": round(item["average_kwh"], 3),
            "record_count": item["count"],
            "note": "Advisory summary; not an official electricity bill."}

@router.get("/daily")
async def daily_usage(
    days: int = Query(30, ge=1, le=365),
    user=Depends(current_user), db=Depends(database),
):
    pipeline = [
        {"$match": {"household_id": user["household_id"]}},
        {"$group": {"_id": {"$dateTrunc": {"date": "$timestamp", "unit": "day"}},
                    "consumption_kwh": {"$sum": "$consumption_kwh"}}},
        {"$sort": {"_id": -1}}, {"$limit": days},
    ]
    cursor = await db.records.aggregate(pipeline)
    rows = [x async for x in cursor]
    return {"items": [{"date": x["_id"].isoformat(), "consumption_kwh": round(x["consumption_kwh"], 3)}
                      for x in reversed(rows)]}
