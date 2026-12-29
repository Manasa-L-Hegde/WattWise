from datetime import datetime, timezone
from io import BytesIO
from uuid import uuid4
import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from app.dependencies import current_user, database

router = APIRouter(prefix="/data", tags=["Data Engineering / ETL"])
REQUIRED = {"timestamp", "consumption_kwh"}

@router.post("/upload")
async def upload_csv(file: UploadFile = File(...), user=Depends(current_user), db=Depends(database)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Please upload a CSV file.")
    raw = await file.read()
    if len(raw) > 20 * 1024 * 1024:
        raise HTTPException(413, "CSV file must be 20 MB or smaller.")
    try:
        frame = pd.read_csv(BytesIO(raw))
    except Exception:
        raise HTTPException(400, "Unable to read the CSV file.")
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise HTTPException(422, f"Missing required columns: {sorted(missing)}")
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], errors="coerce", utc=True)
    frame["consumption_kwh"] = pd.to_numeric(frame["consumption_kwh"], errors="coerce")
    invalid = frame["timestamp"].isna() | frame["consumption_kwh"].isna() | (frame["consumption_kwh"] < 0)
    rejected = int(invalid.sum())
    frame = frame.loc[~invalid].drop_duplicates(subset=["timestamp"], keep="first")
    if frame.empty:
        raise HTTPException(422, "No valid consumption rows were found.")
    now = datetime.now(timezone.utc)
    docs = []
    for row in frame.to_dict("records"):
        docs.append({
            "_id": str(uuid4()), "user_id": user["id"],
            "household_id": user["household_id"],
            "timestamp": row["timestamp"].to_pydatetime(),
            "consumption_kwh": float(row["consumption_kwh"]),
            "appliance": str(row.get("appliance", "")) or None,
            "source": "csv_upload", "source_file": file.filename, "created_at": now,
        })
    await db.records.insert_many(docs)
    total = len(docs) + rejected
    quality = round((len(docs) / total) * 100, 2) if total else 0
    return {
        "message": "CSV validated and readings saved.",
        "filename": file.filename,
        "inserted_rows": len(docs),
        "rejected_rows": rejected,
        "data_quality_score": quality,
        "note": "This starter performs Pandas validation. Connect the team's full ETL pipeline when its function contract is ready.",
    }
