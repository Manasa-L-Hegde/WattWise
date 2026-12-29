from pymongo import AsyncMongoClient
from app.core.config import settings

client: AsyncMongoClient | None = None
db = None

async def connect_db():
    global client, db
    if not settings.MONGODB_URI:
        raise RuntimeError("MONGODB_URI is missing. Create backend/.env from .env.example.")
    client = AsyncMongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=8000)
    await client.admin.command("ping")
    db = client[settings.MONGODB_DATABASE]
    await db.users.create_index("email", unique=True)
    await db.records.create_index([("household_id", 1), ("timestamp", 1)])
    await db.records.create_index("user_id")
    print("WattWise connected to MongoDB Atlas.")

async def close_db():
    global client, db
    if client is not None:
        await client.close()
    client = None
    db = None

def get_db():
    if db is None:
        raise RuntimeError("Database is not connected. Check backend/.env and MongoDB Atlas.")
    return db
